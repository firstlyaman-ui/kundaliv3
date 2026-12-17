"""Rule-based interpretation engine: Facts -> X (khand 2 + ek nazar content) in one language (hi | en).
Both languages are built by the same code path so the structures are identical (needed for the bilingual zip)."""
from ..log import skipped as _skipped
import datetime as dt
from ..engine import LORD, PL
from ..lex import sign, pl, nak, ordh, lordn, area, short, dig, dlong, dmy, my, house_word, join
from ..analysis import fyear, KENDRA, TRIKONA, DUSTHANA
from .lib_a import LAGNA, RASHI, NAK
from .lib_b import KARAKA, PH, DIG_MOD, RETRO, COMB, REMEDY, GEM, DAY, COLOR, TR
from .lib_c import YOGA, HOW, VIP, PARI, OTHER, KEMA_CANC, KEMA_ON, SADE_PH, DHAIYA, FN
from .topics import TOPIC, CHILD, CAREER_BY
from ..heads import CAUTION
from ..translit import d2l
from ..i18n_dict import _syl
CAUTION_EN=dict(
 ghaat="The ghaat chakra traditionally marks days for extra care; take big decisions thoughtfully on these days. It is nothing to fear.",
 dosha="Every dosha has classical remedies; do not give in to pressure for any puja or expense.",
 mantra="Mantra: 11 or 108 times as per your faith; the feeling matters more than the count.",
 health="These indications are not a substitute for medical advice; see a doctor for any health problem.",
 health_child="These indications are not a substitute for medical advice; if the child has any trouble, first see a paediatrician.",
 gem_adult="Wear any gemstone only after a full chart review (dasha, planetary strength and house placement) and on the advice of a qualified astrologer. A gemstone is not a substitute for medicine, effort or good judgement.",
 invest="This is not investment advice; it is only a tendency shown by the chart. Take any major financial decision after consulting a registered financial adviser.",
 santan="On children, the chart only shows tendencies; there is no guarantee or fixed timing. For every question on family planning and health, the doctor's advice is final.",
 gem="Wear any gemstone only after a full chart review (dasha, planetary strength and house placement) and on the advice of a qualified astrologer. Children do not need gemstones.",
 disclaimer="This report is guidance based on astrological calculation and traditional principles; do not base any medical, legal or financial decision on it.",
 gana="Gana does not mean a good or bad nature; it is mainly used in guna matching.")
BHAGYA_AGE={'Sun':22,'Moon':24,'Mars':28,'Mercury':32,'Jupiter':16,'Venus':25,'Saturn':36,'Rahu':42,'Ketu':48}
NAMAK=None
def _f(d,**k):
    try: return d.format(**k)
    except Exception:
        _skipped(); return d
# child-appropriate transit phrasing, index = house from Moon - 1
_J=[("नई रुचियाँ एवं आत्मविश्वास; खान-पान में संयम","new interests and confidence; moderation in food"),
("वाणी एवं पढ़ाई में निखार; परिवार का साथ","speech and studies improve; family support"),
("साहस बढ़ता है; अधिक मेहनत से अच्छा फल","courage grows; extra effort brings good results"),
("घर में शांति पर ध्यान; पढ़ाई का स्थान व्यवस्थित रखें","keep peace at home; keep the study space tidy"),
("पढ़ाई, बुद्धि एवं रचनात्मकता के लिए बहुत अच्छा समय","a very good time for studies, intellect and creativity"),
("दिनचर्या एवं स्वास्थ्य-आदतों पर ध्यान","attention to routine and healthy habits"),
("मित्रता एवं मेल-जोल के लिए अच्छा समय","a good time for friendships and social skills"),
("धैर्य रखें; बड़े बदलाव धीरे-धीरे अपनाएँ","be patient; take big changes slowly"),
("गुरुजनों का आशीर्वाद; सीखने एवं यात्रा के लिए शुभ","blessings of teachers; good for learning and trips"),
("ज़िम्मेदारियाँ एवं उपलब्धियाँ; प्रयास को पहचान","responsibility and achievement; effort gets noticed"),
("उपलब्धियाँ, पुरस्कार एवं अच्छे मित्र","achievements, prizes and good friends"),
("नींद एवं आराम पर ध्यान; बाहर की यात्राएँ","attention to sleep and rest; outings and trips")]
_S=[("दिनचर्या एवं स्वास्थ्य में अनुशासन आवश्यक","discipline in routine and health is needed"),
("वाणी एवं खान-पान में संयम","restraint in speech and diet"),
("मेहनत से साहस एवं सफलता","courage and success through effort"),
("घर में शांत वातावरण; पढ़ाई में धैर्य","a calm home; patience with studies"),
("पढ़ाई में निरंतरता आवश्यक; जल्दबाज़ी न करें","steady study is needed; avoid haste"),
("प्रतियोगिता एवं खेल में अच्छा प्रदर्शन","good results in competitions and sports"),
("मित्रों के साथ धैर्य एवं सहयोग","patience and cooperation with friends"),
("स्वास्थ्य एवं सुरक्षा पर अतिरिक्त ध्यान","extra attention to health and safety"),
("बड़ों का मार्गदर्शन लें; नियमित प्रयास","take guidance from elders; steady effort"),
("ज़िम्मेदारी सीखने का समय; अनुशासन","a time to learn responsibility and discipline"),
("मेहनत का अच्छा फल; उपलब्धियाँ","good returns on effort; achievements"),
("नींद एवं स्क्रीन-समय पर ध्यान","watch sleep and screen time")]
_R=[("मन में बेचैनी हो सकती है; ध्यान एवं खेल सहायक","some restlessness; meditation and play help"),
("वाणी एवं खान-पान में संयम","restraint in speech and diet"),
("नई चीज़ें सीखने का उत्साह; साहस","eagerness to learn new things; courage"),
("घर में शांत वातावरण बनाए रखें","keep the home calm"),
("पढ़ाई में ध्यान भटक सकता है; छोटे सत्र रखें","focus may wander; keep study sessions short"),
("प्रतियोगिता में अच्छा प्रदर्शन","good results in competitions"),
("मित्र चुनने में विवेक","choose friends wisely"),
("सुरक्षा एवं स्वास्थ्य पर ध्यान","attention to safety and health"),
("नए विचार एवं जिज्ञासा","new ideas and curiosity"),
("नई गतिविधियों में रुचि","interest in new activities"),
("उपलब्धियाँ एवं नए मित्र","achievements and new friends"),
("नींद एवं स्क्रीन-समय पर ध्यान","watch sleep and screen time")]
CHILD_TR={'Jupiter':_J,'Saturn':_S,'Rahu':_R}

CARE_H={1:("स्वास्थ्य एवं आत्मविश्वास पर नियमित ध्यान","steady attention to health and self-confidence"),2:("वाणी में मधुरता एवं बचत का अनुशासन","gentle speech and disciplined saving"),
3:("जल्दबाज़ी से बचें; भाई-बहनों से संवाद","avoid haste; keep talking with siblings"),4:("घर एवं मन की शांति के लिए समय दें","make time for peace at home and of mind"),
5:("पढ़ाई एवं निर्णयों में धैर्य; सट्टे से दूरी","patience in studies and decisions; no speculation"),6:("दिनचर्या, खान-पान एवं ऋण पर नियंत्रण","routine, diet and control of debt"),
7:("संबंधों में संवाद एवं धैर्य","dialogue and patience in relationships"),8:("अचानक बदलावों के लिए बचत एवं तैयारी","savings and readiness for sudden changes"),
9:("बड़ों एवं गुरुजनों का मार्गदर्शन लें","seek guidance from elders and teachers"),10:("कार्य में धैर्य एवं निरंतरता","patience and consistency at work"),
11:("मित्रों से अपेक्षा सीमित; अपने प्रयास पर भरोसा","limit expectations of friends; trust your own effort"),12:("व्यय एवं नींद पर नियंत्रण","control spending and protect sleep")}
CARE_C={1:("स्वास्थ्य, खेल एवं आत्मविश्वास","health, play and self-confidence"),2:("मीठी वाणी एवं अच्छे भोजन की आदत","kind speech and good eating habits"),3:("जल्दबाज़ी की छोटी गलतियाँ; भाई-बहनों से मेल","small slips from haste; getting along with siblings"),
4:("घर का शांत वातावरण एवं माँ का साथ","a calm home and time with mother"),5:("पढ़ाई में नियमितता एवं एकाग्रता","regular study and concentration"),6:("दिनचर्या, खान-पान एवं छोटी चोटों से सावधानी","routine, diet and care with small injuries"),
7:("मित्रों एवं दूसरों से मिल-जुलकर रहना","getting along with friends and others"),8:("अचानक बदलावों में धैर्य एवं सुरक्षा","patience and safety during sudden changes"),9:("शिक्षकों एवं बड़ों का सम्मान","respect for teachers and elders"),
10:("ज़िम्मेदारी की छोटी आदतें","small habits of responsibility"),11:("मित्रों का सही चुनाव","choosing friends well"),12:("नींद का समय एवं स्क्रीन सीमित","bedtime and limited screen time")}
class Gen:
    def __init__(s,F,L,name_hi,name_en,gender='M'):
        s.F=F; s.L=L; s.hi=(L=='hi'); s.c=F.c; s.g=gender
        s.NM=name_hi if s.hi else name_en
        first=s.NM.split()[0]
        s.first=first
        s.child=F.child
        if s.child: s.hdr=(f'चि. {first}' if s.hi else first)
        else: s.hdr=(f'{first} जी' if s.hi else first)
        s.now=F.now
    # ---- helpers
    def cap(s,x): return x if s.hi else x[:1].upper()+x[1:]
    def lc(s,x): return x if s.hi else x[:1].lower()+x[1:]
    def t(s,a,b=None):
        if b is None: return a[0] if s.hi else a[1]
        return a if s.hi else b
    def pl(s,p): return pl(p,s.L)
    def sg(s,i): return sign(i,s.L)
    def hw(s,h): return house_word(h,s.L)
    def od(s,h): return ordh(h,s.L)
    def ar(s,h): return area(h,s.L)
    def sh(s,h): return short(h,s.L)
    def dg(s,d): return dig(d,s.L)
    def dl(s,d): return dlong(d,s.L)
    def my(s,d): return my(d,s.L)
    def j(s,xs): return join(list(xs),s.L)
    def cau(s,k): return CAUTION[k] if s.hi else CAUTION_EN[k]
    def age_at(s,d): return (d-s.c.local).days/365.2425
    def you(s): return s.t('आप','you')
    def lords_of(s,p): return [lordn(h,s.L) for h in s.F.owns(p)]
    def areas_of(s,p): return [s.sh(h) for h in s.F.owns(p)]
    def dasha_name(s,k):
        sep='–'; return sep.join(s.pl(p) for p in k)
    def md_span(s,k): return s.F.T[k]
    # ---- planet sentence pieces
    def planet_core(s,p):
        F=s.F; P=F.P[p]; h=P['house']
        parts=[f"{s.pl(p)} {s.t('का','is in')} {s.hw(h)}" if not s.hi else f"{s.pl(p)} {s.hw(h)} में {s.sg(P['sign'])} राशि में है",]
        if not s.hi: parts=[f"{s.pl(p)} is in the {s.hw(h)} in {s.sg(P['sign'])}"]
        txt=parts[0]+': '+s.t(PH[p][h-1])
        if p not in('Rahu','Ketu'): txt+='; '+s.t(DIG_MOD[P['dig']])
        if P['dig']=='debilitated' and F.nb(p):
            txt+=s.t(f" (नीचभंग: {s.pl(F.nb(p))} की स्थिति से यह कमज़ोरी काफ़ी सीमा तक दूर होती है)",f" (neechabhanga: the placement of {s.pl(F.nb(p))} largely cancels this weakness)")
        if P['retro']: txt+=s.t('। ','. ')+s.cap(s.t(RETRO))
        if P['combust']: txt+=s.t('। ','. ')+s.cap(s.t(COMB))
        return txt+s.t('।','.')
    def lord_line(s,h):
        F=s.F; L_=F.lord(h); lh=F.h_of(L_)
        if lh==h:
            return s.t(f"{s.od(h)} भाव का स्वामी {s.pl(L_)} अपने ही भाव में ({s.dg(F.P[L_]['dig'])}) है, अतः {s.ar(h)} के विषय सुरक्षित एवं सुदृढ़ रहते हैं।",
                       f"The lord of the {s.od(h)} house, {s.pl(L_)}, sits in its own house ({s.dg(F.P[L_]['dig'])}), which protects and strengthens {s.ar(h)}.")
        return s.t(f"{s.od(h)} भाव का स्वामी {s.pl(L_)} {s.hw(lh)} में ({s.dg(F.P[L_]['dig'])}) है, अतः {s.ar(h)} के विषय {s.ar(lh)} से जुड़ते हैं।",
                   f"The lord of the {s.od(h)} house, {s.pl(L_)}, sits in the {s.hw(lh)} ({s.dg(F.P[L_]['dig'])}), linking {s.ar(h)} with {s.ar(lh)}.")
    def sav_line(s,h):
        v=s.F.sav(h)
        q=('high' if v>=30 else 'avg' if v>=25 else 'low')
        return s.t(f"सर्वाष्टक में इस भाव को {v} अंक मिले हैं ({ {'high':'औसत से अधिक','avg':'औसत','low':'औसत से कम'}[q] })।",
                   f"In sarvashtakavarga this house scores {v} points ({ {'high':'above average','avg':'average','low':'below average'}[q] }).")
    def strength_key(s,p):
        x=s.F.strong(p); return 'strong' if x>=1.5 else ('moderate' if x>=-0.5 else 'weak')
    SW={'strong':('बलवान','strong'),'moderate':('मध्यम','moderate'),'weak':('कमज़ोर','weak')}
    def strength_word(s,p): return s.t(s.SW[s.strength_key(p)])
    # ====================================================== opening heads
    def opening(s):
        F=s.F; c=s.c; Lg=LAGNA[F.lag]; R=[]
        ln=s.sg(F.lag); rn=s.sg(F.ms); nk=nak(F.nak,s.L)
        R.append(dict(key='prastavana',title=s.t('कुंडली फल – प्रस्तावना','Chart reading – introduction'),
          formal=[s.t(f"{s.NM} की जन्म कुंडली {ln} लग्न, {rn} राशि एवं {nk} नक्षत्र (चरण {F.pada}) की है। यह फल शास्त्रीय नियमों के आधार पर तैयार किया गया है: ग्रह की राशि, भाव, बल, दृष्टि, योग एवं दशा।",
                      f"{s.NM}'s birth chart has {ln} ascendant, {rn} moon sign and {nk} nakshatra (pada {F.pada}). This reading follows classical rules: each planet's sign, house, strength, aspects, yogas and dasha."),
                  s.t("प्रत्येक शीर्षक में पहले शास्त्रीय वाक्य, फिर सरल शब्दों में उसका अर्थ एवं अंत में व्यावहारिक सुझाव दिया गया है। कुंडली प्रवृत्तियाँ बताती है, निश्चित घटनाएँ नहीं; परिश्रम, विवेक एवं परिस्थितियाँ फल को बदलती हैं।",
                      "Each head gives the classical statement first, then its meaning in simple words, and finally a practical suggestion. A chart shows tendencies, not fixed events; effort, judgement and circumstances shape the results.")],
          saral=s.t("यह खंड आपकी कुंडली को आसान भाषा में समझाता है। जो बातें अच्छी हैं उनका भरपूर उपयोग करें, और जहाँ सावधानी लिखी है वहाँ थोड़ा ध्यान रखें; डरने की कोई बात नहीं है।",
                    "This section explains the chart in plain language. Make full use of the strengths, and take a little care where caution is noted; there is nothing to fear."),
          sujhav=s.t("पहले 'एक नज़र में' पृष्ठ पढ़ें, फिर अपनी रुचि के शीर्षक; हर शीर्षक का सुझाव भाग सबसे काम का है।",
                     "Read the 'At a glance' page first, then the heads that interest you; the suggestion in each head is the most practical part.")))
        # prakriti
        mdig=F.P['Moon']['dig']
        R.append(dict(key='prakriti',title=s.t('प्रकृति एवं स्वभाव','Nature and temperament'),
          formal=[s.t(Lg[0],Lg[2]), s.t(RASHI[F.ms]), s.t(f"जन्म नक्षत्र {nk} स्वभाव में {NAK[F.nak][2]} देता है।",f"The birth nakshatra {nk} adds {NAK[F.nak][3]}."),
                  s.planet_core('Moon')],
          saral=s.t(Lg[1],Lg[3]),
          sujhav=s.t(f"अपनी स्वाभाविक शक्ति का उपयोग करें; लग्नेश {s.pl(F.LL)} के लिए: {REMEDY[F.LL][0][0]}।",f"Use your natural strengths; for the lagna lord {s.pl(F.LL)}: {s.lc(REMEDY[F.LL][0][1])}.")))
        # sharir
        occ1=[p for p in F.occ(1)]
        fr=[s.t(f"{ln} लग्न में प्रायः {Lg[4]} देखा जाता है।",f"{ln} rising often gives {Lg[5]}."),
            s.t(f"लग्नेश {s.pl(F.LL)} {s.hw(F.h_of(F.LL))} में ({s.dg(F.P[F.LL]['dig'])}) है; ",f"The lagna lord {s.pl(F.LL)} is in the {s.hw(F.h_of(F.LL))} ({s.dg(F.P[F.LL]['dig'])}); ")+s.t(DIG_MOD[F.P[F.LL]['dig']])+s.t('।','.')]
        if occ1: fr.append(s.t(f"लग्न में {s.j(s.pl(p) for p in occ1)} की उपस्थिति रूप एवं ऊर्जा पर अपनी छाप छोड़ती है।",f"{s.j(s.pl(p) for p in occ1)} in the ascendant leave{'s' if len(occ1)==1 else ''} a mark on looks and energy."))
        asp=F.aspected_by(1)
        if asp: fr.append(s.t(f"लग्न पर {s.j(s.pl(p) for p in asp)} की दृष्टि है।",f"The ascendant is aspected by {s.j(s.pl(p) for p in asp)}."))
        R.append(dict(key='sharir',title=s.t('शारीरिक लक्षण','Physical traits'),formal=fr,
          saral=s.t("शरीर की बनावट जन्म-लग्न से जुड़ी प्रवृत्ति है; खान-पान, व्यायाम एवं नींद इसे सबसे अधिक बदलते हैं।","Build is a tendency linked to the ascendant; diet, exercise and sleep change it the most."),
          caution=('health_child' if s.child else 'health')))
        # mahatva (Q/A)
        strongest=max(PL[:7],key=lambda p:F.P[p]['ratio'] or 0)
        yk=[p for p in PL[:7] if F.fn[p]=='yogakaraka']
        md,ad=F.cur_md,F.cur_ad
        qa=[(s.t('लग्न एवं लग्नेश','Ascendant and its lord'),f"{ln} · {s.pl(F.LL)} ({s.hw(F.h_of(F.LL))})"),
            (s.t('चंद्र राशि एवं राशि स्वामी','Moon sign and its lord'),f"{rn} · {s.pl(LORD[F.ms])}"),
            (s.t('जन्म नक्षत्र','Birth nakshatra'),f"{nk} ({s.t('चरण','pada')} {F.pada}) · {s.t('देवता','deity')}: {NAK[F.nak][0 if s.hi else 1]}"),
            (s.t('षड्बल में सबसे बलवान ग्रह','Strongest planet by shadbala'),f"{s.pl(strongest)} ({F.P[strongest]['ratio']:.2f})"),
            (s.t('योगकारक ग्रह','Yogakaraka planet'),s.j(s.pl(p) for p in yk) if yk else s.t('इस लग्न के लिए कोई एक योगकारक नहीं','no single yogakaraka for this ascendant')),
            (s.t('वर्तमान दशा','Current dasha'),f"{s.dasha_name(md)} {s.t('महादशा','mahadasha')} · {s.dasha_name(ad)} {s.t('अंतर्दशा','antardasha')}"),
            (s.t('शुभ दिन','Favourable days'),s.j(s.t(DAY[p]) for p in dict.fromkeys([F.LL,LORD[F.ms],F.lord(9)]))),
            (s.t('शुभ रंग','Favourable colours'),s.j(s.t(COLOR[p]) for p in dict.fromkeys([F.LL,F.lord(9),F.lord(5)])))]
        R.append(dict(key='mahatva',title=s.t('महत्त्वपूर्ण जानकारी','Key facts'),qa=qa,
          saral=s.t("ये आपकी कुंडली के मूल परिचय-बिंदु हैं; आगे के सभी फल इन्हीं पर टिके हैं।","These are the basic identity points of the chart; every reading that follows rests on them.")))
        R.append(dict(key='lagnaphal',title=s.t('लग्न फल','Ascendant reading'),
          formal=[s.t(Lg[0],Lg[2]), s.planet_core(F.LL), s.sav_line(1)],saral=s.t(Lg[1],Lg[3]),
          sujhav=s.t(f"{s.t(DAY[F.LL])} को लग्नेश {s.pl(F.LL)} से जुड़ा अच्छा आचरण अपनाएँ: {REMEDY[F.LL][0][0]}।",f"On {s.t(DAY[F.LL])}s, follow the good conduct linked to the lagna lord {s.pl(F.LL)}: {s.lc(REMEDY[F.LL][0][1])}.")))
        rl=LORD[F.ms]
        R.append(dict(key='rashiphal',title=s.t('राशि फल','Moon-sign reading'),
          formal=[s.t(RASHI[F.ms]), s.planet_core('Moon'), s.t(f"राशि स्वामी {s.pl(rl)} {s.hw(F.h_of(rl))} में ({s.dg(F.P[rl]['dig'])}) है।",f"The moon-sign lord {s.pl(rl)} is in the {s.hw(F.h_of(rl))} ({s.dg(F.P[rl]['dig'])}).")],
          saral=s.t("चंद्र राशि मन का स्वभाव बताती है: आप किस बात से प्रसन्न होते हैं और किससे बेचैन। मन को समझकर चलें तो निर्णय बेहतर होते हैं।","The moon sign shows how the mind works: what makes you happy and what makes you restless. Knowing it leads to better decisions.")))
        nl=['Ketu','Venus','Sun','Moon','Mars','Rahu','Jupiter','Saturn','Mercury'][F.nak%9]
        syl=F.av['syllable']
        R.append(dict(key='nakshatra',title=s.t('नक्षत्र फल','Nakshatra reading'),
          formal=[s.t(f"जन्म नक्षत्र {nk}, चरण {F.pada}; नक्षत्र स्वामी {s.pl(nl)} एवं देवता {NAK[F.nak][0]} हैं। यह नक्षत्र {NAK[F.nak][2]} का संकेत देता है।",
                      f"Birth nakshatra {nk}, pada {F.pada}; its lord is {s.pl(nl)} and its deity {NAK[F.nak][1]}. It indicates {NAK[F.nak][3]}."),
                  s.t(f"नक्षत्र स्वामी {s.pl(nl)} से ही जन्म की विंशोत्तरी दशा आरंभ हुई; {s.pl(nl)} {s.hw(F.h_of(nl))} में है।",f"The Vimshottari dasha at birth began with the nakshatra lord {s.pl(nl)}, which sits in the {s.hw(F.h_of(nl))}."),
                  s.t(f"इस चरण का नामाक्षर “{syl}” है।",f"The name syllable for this pada is “{_syl(syl)}”.")],
          saral=s.t(f"आपके नक्षत्र की मूल शक्ति है: {NAK[F.nak][2]}।",f"Your nakshatra's core strength: {NAK[F.nak][3]}.")))
        return R
    # ====================================================== graha / bhava
    def grahas(s):
        F=s.F; G=[]
        for p in PL:
            f=s.t(f"{s.pl(p)} {KARAKA[p][0]} का कारक है। ",f"{s.pl(p)} signifies {KARAKA[p][1]}. ")+s.planet_core(p)
            o=F.owns(p)
            if o: f+=' '+s.t(f"यह {s.j(lordn(h,s.L) for h in o)} है, अतः {s.j(s.sh(h) for h in o)} के विषय इसकी स्थिति से प्रभावित होते हैं।",
                              f"As {s.j(lordn(h,s.L) for h in o)}, it carries the themes of {s.j(s.sh(h) for h in o)}.")
            else: f+=' '+s.t(f"छाया ग्रह होने से यह राशि स्वामी {s.pl(LORD[F.P[p]['sign']])} के अनुसार फल देता है।",f"As a shadow planet it acts through its sign lord {s.pl(LORD[F.P[p]['sign']])}.")
            wk=s.strength_key(p); w=s.strength_word(p); hs_=list(dict.fromkeys([F.h_of(p)]+o))
            sr=s.t(f"{s.pl(p)} इस कुंडली में {w} है। यह {s.j(s.sh(h) for h in hs_)} के विषयों में {({'strong':'अच्छा साथ देता है','moderate':'मिला-जुला फल देता है','weak':'धैर्य एवं प्रयास के बाद फल देता है'})[wk]}।",
                   f"{s.pl(p)} is {w} in this chart. In matters of {s.j(s.sh(h) for h in hs_)} it {({'strong':'supports you well','moderate':'gives mixed results','weak':'gives results after patience and effort'})[wk]}.")
            G.append((p,f,sr))
        weak=[p for p in PL[:7] if F.strong(p)<-0.5]
        gs=s.t(f"बलवान ग्रहों के विषयों में अवसर पकड़ें; {('कमज़ोर ग्रहों (' + s.j(s.pl(p) for p in weak) + ') के लिए सरल उपाय शीर्षक देखें।') if weak else 'सभी ग्रह मध्यम से अधिक बल के हैं; सामान्य संयम पर्याप्त है।'}",
               f"Seize opportunities in the areas of the strong planets; {('for the weaker planets (' + s.j(s.pl(p) for p in weak) + ') see the remedies head.') if weak else 'all planets have moderate or better strength; ordinary restraint is enough.'}")
        return G,gs
    def bhavas(s):
        F=s.F; B=[]
        for h in range(1,13):
            occ=F.occ(h); lv=F.level(h)
            f=s.t(f"{s.od(h)} भाव ({s.ar(h)}) में {s.sg((F.lag+h-1)%12)} राशि है। ",f"The {s.od(h)} house ({s.ar(h)}) holds {s.sg((F.lag+h-1)%12)}. ")+s.lord_line(h)
            if occ: f+=' '+s.t(f"इस भाव में {s.j(s.pl(p) for p in occ)} स्थित {'हैं' if len(occ)>1 else 'है'}: ",f"{s.j(s.pl(p) for p in occ)} {'occupy' if len(occ)>1 else 'occupies'} it: ")+'; '.join(s.t(PH[p][h-1]) for p in occ)+s.t('।','.')
            asp=F.aspected_by(h)
            if asp: f+=' '+s.t(f"इस पर {s.j(s.pl(p) for p in asp)} की दृष्टि है।",f"It is aspected by {s.j(s.pl(p) for p in asp)}.")
            f+=' '+s.sav_line(h)
            sr={'good':s.t(f"{s.sh(h)} के विषय इस कुंडली की ताक़त हैं; यहाँ प्रयास जल्दी फल देता है।",f"{s.sh(h).capitalize()} is a strength of this chart; effort here pays off quickly."),
                'mixed':s.t(f"{s.sh(h)} के विषयों में मिला-जुला फल है; सही समय एवं योजना से परिणाम अच्छे रहते हैं।",f"{s.sh(h).capitalize()} shows mixed results; good timing and planning bring good outcomes."),
                'care':s.t(f"{s.sh(h)} के विषयों में धैर्य एवं सावधानी रखें; यहाँ फल धीरे पर पक्के आते हैं।",f"Be patient and careful in matters of {s.sh(h)}; results here come slowly but surely.")}[lv]
            B.append((f,sr))
        good=[h for h in range(1,13) if F.level(h)=='good']; care=[h for h in range(1,13) if F.level(h)=='care']
        bs=s.t(f"मज़बूत भाव ({s.j(s.od(h) for h in good)}) आपके अवसर हैं; सावधानी वाले भावों ({s.j(s.od(h) for h in care)}) के विषयों में बड़े निर्णय सलाह से लें।" if care else f"मज़बूत भाव ({s.j(s.od(h) for h in good)}) आपके अवसर हैं; बाकी भावों में नियमित प्रयास पर्याप्त है।",
               f"The strong houses ({s.j(s.od(h) for h in good)}) are your opportunities; in the houses needing care ({s.j(s.od(h) for h in care)}) take big decisions with advice." if care else f"The strong houses ({s.j(s.od(h) for h in good)}) are your opportunities; steady effort is enough elsewhere.")
        return B,bs
    # ====================================================== topics
    def topic_level(s,T):
        F=s.F; hs=T['h']; x=sum(F.house_score(h)*(2 if i==0 else 1) for i,h in enumerate(hs))/(len(hs)+1)
        x+=0.3*sum(F.strong(p) for p in T['k'])/len(T['k'])
        return 'good' if x>=1.2 else ('mixed' if x>=-0.8 else 'care')
    def activation(s,hs,ks):
        """which current/upcoming dasha lords touch these houses"""
        F=s.F; out=[]
        cand=[F.cur_ad]+[k for k in F.ads_between(s.now,s.now+dt.timedelta(days=365*4)) if k!=F.cur_ad][:5]
        for k in cand:
            p=k[1]
            if p in ks or F.h_of(p) in hs or any(h in hs for h in F.owns(p)):
                a,b=F.T[k]; out.append((k,a,b))
        return out[:2]
    def topics(s):
        F=s.F; out=[]; cued={}
        src=CHILD if s.child else TOPIC
        for key,T in src.items():
            if key=='vivah':
                T=dict(T,k=('Venus',) if s.g=='M' else ('Jupiter',))
            lv=s.topic_level(T)
            if key=='vivah' and lv=='good' and sum(p in('Saturn','Mars','Rahu','Ketu','Sun') for p in F.occ(7))>=2: lv='mixed'   # matches the Life Book
            txt=T[lv]
            h0=T['h'][0]
            fr=[s.t(txt[0],txt[2]), s.lord_line(h0)]
            occ=F.occ(h0)
            if occ: fr.append(s.t(f"{s.hw(h0)} में {s.j(s.pl(p) for p in occ)}: ",f"In the {s.hw(h0)}, {s.j(s.pl(p) for p in occ)}: ")+'; '.join(s.t(PH[p][h0-1]) for p in occ)+s.t('।','.'))
            ks=[p for p in T['k']]
            fr.append(s.t(f"कारक ग्रहों का बल: {s.j(f'{s.pl(p)} ({s.strength_word(p)})' for p in ks)}।",
                          f"Strength of the significators: {s.j(f'{s.pl(p)} ({s.strength_word(p)})' for p in ks)}."))
            if key=='karya':
                cp=list(dict.fromkeys([F.lord(10)]+F.occ(10)+[max(PL[:7],key=lambda p:F.strong(p))]))[:3]
                fr.append(s.t(f"दशमेश एवं दशम भाव के ग्रहों के अनुसार उपयुक्त क्षेत्र: {'; '.join(CAREER_BY[p][0] for p in cp)}।",f"Suitable fields from the 10th lord and 10th-house planets: {'; '.join(CAREER_BY[p][1] for p in cp)}."))
            if key=='vivah' and not s.child:
                m=F.manglik(); 
                fr.append(s.t("मांगलिक विचार के लिए 'दोष विचार' शीर्षक देखें; विवाह से पूर्व दोनों कुंडलियों का संपूर्ण मिलान करें।","For the manglik question see the dosha head; before marriage, match both charts in full."))
            act=s.activation(T['h'],T['k'])
            if act:
                # name a period not already named under another topic when one fits, so the same line is not repeated
                k,a,b=next((x for x in act if x[0] not in cued),act[0])
                n=cued.get(k,0); cued[k]=n+1
                CUE=[("दशा संकेत: {d} अंतर्दशा ({a} से {b}) इन विषयों को सक्रिय करती है।","Dasha cue: the {d} antardasha ({a} to {b}) activates these matters."),
                     ("समय: {a} से {b} तक चलने वाली {d} अंतर्दशा में ये बातें आगे आती हैं।","Timing: these matters come forward in the {d} antardasha, running {a} to {b}."),
                     ("{d} अंतर्दशा ({a}–{b}) इस विषय को भी छूती है।","The {d} antardasha ({a} to {b}) touches this subject as well.")]
                hi,en=CUE[n%len(CUE)]
                fr.append(s.t(hi.format(d=s.dasha_name(k),a=dmy(a),b=dmy(b)),en.format(d=s.dasha_name(k),a=dmy(a),b=dmy(b))))
            h=dict(key=key,title=s.t(T['t']),formal=fr,saral=s.t(txt[1],txt[3]),sujhav=s.t(T['s']))
            if T.get('caution'): h['caution']=s.cau(T['caution'])
            out.append(h)
        return out
    # ====================================================== yogas
    def yogas(s):
        F=s.F; Y=F.yogas(); sub=[]; sar=[]
        for key,d in Y:
            e=YOGA[key]; k={}
            for nm in ('a','b','p','by','n'):
                if nm in d:
                    v=d[nm]; k[nm]=s.j(s.pl(x) for x in v) if isinstance(v,list) else s.pl(v)
            for nm in ('h','ha','hb','at'):
                if nm in d: k[nm]=s.hw(d[nm])
            if 'how' in d: k['how']=s.t(HOW[d['how']])
            if 'kind' in d: k['kind']=s.t((VIP if key=='viparita' else PARI)[d['kind']])
            if 'pl' in d: k['pl']=s.j(s.pl(x) for x in d['pl'])
            name=_f(s.t(e[0],e[1]),**k); body=_f(s.t(e[2],e[3]),**k)
            if key=='gajakesari' and not d.get('strong',True): body+=s.t(" (गुरु पर दबाव होने से फल मध्यम)"," (results moderate since Jupiter is under strain)")
            if key=='budhaditya' and d.get('combust'): body+=s.t(" बुध अस्त होने से फल प्रयास से खुलते हैं।"," Mercury is combust, so results open up with effort.")
            sub.append((name,body))
            if len(e)>=6: sar.append(_f(s.t(e[4],e[5]),**k))
        sar=list(dict.fromkeys(sar))[:3]
        h=dict(key='yoga',title=s.t('कुंडली के शुभ योग','Auspicious yogas in the chart'),
          formal=[s.t(f"इस कुंडली में शास्त्रीय नियमों से {len(Y)} योग पहचाने गए हैं। परंपरा में इन योगों की व्याख्या में संबंधित दशा और ग्रह-बल को भी देखा जाता है; ये निश्चित परिणाम नहीं हैं।",f"{len(Y)} yogas were identified by classical rules. Traditional interpretation also considers the relevant dashas and planetary strength; these patterns do not guarantee outcomes.") if Y else
                  s.t("इस कुंडली में कोई प्रमुख शास्त्रीय योग स्पष्ट रूप से नहीं बनता; इसका अर्थ कमज़ोरी नहीं है, फल भावों एवं दशाओं से मिलते हैं।","No major classical yoga forms clearly in this chart; that is not a weakness, results come through the houses and dashas.")],
          sub=sub, saral=' '.join(sar) if sar else s.t("आपकी सफलता का आधार नियमित परिश्रम एवं सही समय है।","Your success rests on steady effort and good timing."),
          sujhav=s.t("जिन योगों के ग्रहों की दशा अभी चल रही है, उनके विषयों पर सबसे अधिक ध्यान दें।","Focus most on the yogas whose planets' dasha is running now."))
        return h,Y
    # ====================================================== doshas
    def doshas(s):
        F=s.F; NMh=s.hdr; D={}
        m=F.manglik(); fl,fm=m['from_lagna'],m['from_moon']
        MH=(1,2,4,7,8,12)
        fr=s.t(f"मांगलिक दोष का विचार लग्न, चंद्र एवं शुक्र से मंगल की स्थिति (प्रथम, द्वितीय, चतुर्थ, सप्तम, अष्टम एवं द्वादश भाव) से किया जाता है। इस कुंडली में मंगल लग्न से {s.hw(fl)}, चंद्र से {s.hw(fm)} एवं शुक्र से {s.hw(m['from_venus'])} में है।",
               f"Manglik dosha is judged from Mars's position from the ascendant, the Moon and Venus (1st, 2nd, 4th, 7th, 8th and 12th houses). Here Mars is in the {s.hw(fl)} from the ascendant, the {s.hw(fm)} from the Moon and the {s.hw(m['from_venus'])} from Venus.")
        lg,mo,ve=m['lagna'],m['moon'],m['venus']
        canc=m['canc']
        CN={'own_or_exalt':("मंगल स्वराशि या उच्च का है","Mars is in its own or exaltation sign"),'house_sign':("मंगल की भाव-राशि स्थिति शास्त्रीय परिहार में आती है","Mars's house-and-sign placement is a classical exception"),
            'jupiter':("मंगल पर गुरु की युति या दृष्टि है","Jupiter conjoins or aspects Mars"),'moon':("मंगल चंद्र के साथ है","Mars is with the Moon"),'lagna':("इस लग्न के लिए मंगल योगकारक या शुभ है","Mars is a yogakaraka or a benefic for this ascendant")}
        if lg or mo or ve:
            src=s.j([x for x,f in ((s.t('लग्न','the ascendant'),lg),(s.t('चंद्र','the Moon'),mo),(s.t('शुक्र','Venus'),ve)) if f])
            if m['strength']=='cancelled':
                v=s.t(f"मंगल {src} से मांगलिक स्थिति में है, किंतु हर स्थिति पर शास्त्रीय परिहार लागू है ({s.j(s.t(CN[x]) for x in canc)}); अतः दोष निरस्त माना जाता है।",f"Mars is in a manglik position from {src}, but a classical exception covers each of them ({s.j(s.t(CN[x]) for x in canc)}), so the dosha is treated as cancelled."); ok=True
            elif canc:
                v=s.t(f"मंगल {src} से मांगलिक स्थिति में है, किंतु परिहार उपस्थित है ({s.j(s.t(CN[x]) for x in canc)}); अतः दोष का प्रभाव बहुत हल्का माना जाता है।",f"Mars is in a manglik position from {src}, but cancellation applies ({s.j(s.t(CN[x]) for x in canc)}), so the effect is considered very mild."); ok=True
            else:
                v=s.t(f"मंगल {src} से मांगलिक स्थिति में है; अतः कुंडली मांगलिक मानी जाती है।",f"Mars is in a manglik position from {src}, so the chart is considered manglik."); ok=False
        else:
            v=s.t(f"अतः {NMh} लग्न, चंद्र एवं शुक्र, तीनों से मांगलिक नहीं हैं।",f"So {NMh} is not manglik from the ascendant, the Moon or Venus."); ok=True
        par=s.t("विवाह से पूर्व दोनों कुंडलियों का संपूर्ण मिलान करें; दोनों पक्षों में समान स्थिति होने पर दोष स्वतः संतुलित माना जाता है। मंगलवार को हनुमान जी की उपासना एवं संयमित वाणी परंपरागत सरल उपाय हैं।",
                "Before marriage, match both charts in full; when both partners have a similar position the dosha is considered balanced. Worshipping Hanuman on Tuesdays and gentle speech are the traditional simple remedies.")
        D['manglik']=dict(title=s.t('मांगलिक दोष विचार' if s.child else 'मांगलिक विचार','Manglik dosha' if s.child else 'Manglik consideration'),formal=[fr],verdict=v,ok=ok,parihar=par,
            saral=(s.t("मांगलिक स्थिति का अर्थ केवल इतना है कि मिलान ध्यान से करें; इससे डरने की कोई बात नहीं।","A manglik position only means matching should be done carefully; there is nothing to fear.") if not ok else s.t("इस विषय पर कोई चिंता नहीं।","Nothing to worry about here.")),
            sujhav=(s.t("बालक के लिए यह विषय अभी केवल जानकारी है; गुण-मिलान विवाह-योग्य आयु में ही देखा जाता है।","For a child this is information only; guna matching is looked at only at marriageable age.") if s.child else s.t("गुण-मिलान के लिए साथी की जन्म-तिथि से मिलान फ़ॉर्म का उपयोग करें।","Use the partner form for guna matching.")))
        ks=F.kaalsarp(); r=F.P['Rahu']['house']; k_=F.P['Ketu']['house']
        typ=ks.get('type'); mg=ks.get('closest_margin')
        kfr=s.t(f"जब सातों ग्रह राहु एवं केतु के एक ही ओर हों तो कालसर्प योग कहा जाता है। इस कुंडली में राहु {s.hw(r)} एवं केतु {s.hw(k_)} में है।",f"When all seven planets lie on one side of the Rahu–Ketu axis it is called kaal sarp yoga. Here Rahu is in the {s.hw(r)} and Ketu in the {s.hw(k_)}.")
        if typ:
            border=(mg is not None and mg<1.5)
            if border:
                kv=s.t(f"सभी ग्रह एक ओर हैं, किंतु एक ग्रह अक्ष से केवल {mg:.1f}° भीतर है; अतः यह सीमा-रेखा पर (आंशिक) स्थिति है और इसे पूर्ण कालसर्प मानने का आधार कमज़ोर है।",f"All planets are on one side, but one lies only {mg:.1f}° inside the axis; this is a borderline (partial) case and the basis for a full kaal sarp is weak."); kok=True
            else:
                kv=s.t("सभी ग्रह राहु-केतु अक्ष के एक ओर हैं; परंपरा के अनुसार कालसर्प योग बनता है। आधुनिक ग्रंथ इसे परिश्रम से उन्नति का योग भी मानते हैं।","All planets are on one side of the Rahu–Ketu axis, so kaal sarp yoga forms by tradition. Many authors also read it as rise through hard work."); kok=False
        else:
            kv=s.t("ग्रह राहु-केतु अक्ष के दोनों ओर हैं; अतः कालसर्प योग नहीं बनता।","Planets lie on both sides of the Rahu–Ketu axis, so there is no kaal sarp yoga."); kok=True
        D['kaalsarp']=dict(title=s.t('कालसर्प योग विचार' if s.child else 'कालसर्प विचार','Kaal sarp yoga' if s.child else 'Kaal sarp consideration'),formal=[kfr],verdict=kv,ok=kok,
            parihar=s.t("परंपरा में राहु-केतु की शांति के लिए सेवा, दान एवं संयम को श्रेष्ठ माना गया है; किसी महँगी पूजा की आवश्यकता नहीं।","Tradition prefers service, charity and restraint for Rahu–Ketu; no expensive ritual is needed."),
            saral=s.t("यह जानकारी भर है; डरने की कोई बात नहीं। कोई महँगी पूजा न कराएँ।","This is only information; nothing to fear. Do not pay for expensive rituals."),
            sujhav=s.t(f"शनिवार को पक्षियों को दाना या ज़रूरतमंद को भोजन; {REMEDY['Rahu'][0][0]}।",f"On Saturdays feed birds or someone in need; {s.lc(REMEDY['Rahu'][0][1])}."))
        gm=F.gandmool(); junction={0:1,8:4,9:1,17:4,18:1,26:4}
        gfr=s.t("अश्विनी, आश्लेषा, मघा, ज्येष्ठा, मूल एवं रेवती, ये छह नक्षत्र गंडमूल कहलाते हैं, क्योंकि ये राशि एवं नक्षत्र की संधि पर पड़ते हैं।","Ashwini, Ashlesha, Magha, Jyeshtha, Mula and Revati are the six gandmool nakshatras, as they fall at the junction of a sign and a nakshatra.")
        if gm and junction.get(F.nak)==F.pada:
            gv=s.t(f"जन्म {nak(F.nak,'hi')} नक्षत्र के {s.od(F.pada)} चरण (संधि चरण) में है; अतः परंपरा अनुसार गंडमूल शांति का विधान है।",f"Birth is in pada {F.pada} (the junction pada) of {nak(F.nak,'en')}, so tradition prescribes a gandmool shanti."); gok=False
        elif gm:
            gv=s.t(f"जन्म-नक्षत्र {nak(F.nak,'hi')} गंडमूल समूह में है, किंतु {s.od(F.pada)} चरण संधि चरण नहीं है; अतः गंडमूल का विशेष प्रभाव नहीं माना जाता।",f"The birth nakshatra {nak(F.nak,'en')} is in the gandmool group, but pada {F.pada} is not the junction pada, so no special effect is considered."); gok=True
        else:
            gv=s.t(f"जन्म-नक्षत्र {nak(F.nak,'hi')} गंडमूल समूह में नहीं है; अतः गंडमूल दोष नहीं है।",f"The birth nakshatra {nak(F.nak,'en')} is not a gandmool nakshatra, so there is no gandmool dosha."); gok=True
        D['gandmool']=dict(title=s.t('गंडमूल विचार','Gandmool consideration'),formal=[gfr],verdict=gv,ok=gok,
            parihar=s.t("परिवार चाहे तो जन्म-नक्षत्र वाले दिन एक छोटी प्रार्थना कर सकता है; यह आवश्यक नहीं है।","If the family wishes, a short prayer on the birth-nakshatra day is enough; it is not required."),
            saral=s.t("इस विषय में चिंता की आवश्यकता नहीं।" if gok else "यह एक परंपरागत शांति-विधि है, डर की बात नहीं; सरल प्रार्थना पर्याप्त है।","Nothing to worry about here." if gok else "This is a traditional peace ritual, not a cause for fear; a simple prayer is enough."),
            sujhav=s.t("जन्म-नक्षत्र वाले दिन ज़रूरतमंद को भोजन कराना शुभ माना गया है।","Feeding someone in need on the birth-nakshatra day is considered auspicious."))
        intro=s.t("दोष विचार में तीन परंपरागत स्थितियाँ देखी जाती हैं: मांगलिक दोष, कालसर्प योग एवं गंडमूल। प्रत्येक का स्पष्ट निष्कर्ष एवं परिहार नीचे दिया गया है।","Three traditional conditions are examined: manglik dosha, kaal sarp yoga and gandmool. A clear conclusion and remedy are given for each.")
        O=F.other_combos(); sub=[]
        for key,d in O:
            e=OTHER[key]; k={x:s.pl(d[x]) for x in ('p','n') if x in d}
            if key=='kemadruma': k['cancel']=s.t(KEMA_CANC if d['cancel'] else KEMA_ON)
            sub.append((_f(s.t(e[0],e[1]),**k),_f(s.t(e[2],e[3]),**k)))
        extra=dict(key='anya',title=s.t('अन्य ध्यान देने योग्य ग्रह-संयोजन','Other noteworthy combinations'),
            formal=[s.t("नीचे वे ग्रह-संयोजन दिए गए हैं जिन्हें परंपरा में विशेष रूप से देखा जाता है; ये भय के नहीं, समझ के विषय हैं।","Below are combinations tradition looks at specially; they are matters for understanding, not fear.") if O else s.t("कोई विशेष ग्रह-संयोजन नहीं है जिस पर अलग से ध्यान देना पड़े।","There is no special combination needing separate attention.")],sub=sub)
        return D,intro,extra
    # ====================================================== sade sati
    def sade(s):
        F=s.F; S=F.saturn_status(); rn=s.sg(F.ms); rows=[]; nowi=None
        prev=s.sg((F.ms-1)%12); nxt=s.sg((F.ms+1)%12)
        formal=s.t(f"जन्म राशि {rn} है, अतः शनि जब {prev}, {rn} एवं {nxt} राशि में भ्रमण करता है तब साढ़ेसाती होती है; चंद्र से चतुर्थ एवं अष्टम शनि ढैया कहलाता है।",
                   f"The moon sign is {rn}, so sade sati runs while Saturn transits {prev}, {rn} and {nxt}; Saturn 4th or 8th from the Moon is called dhaiya.")
        def ph_of(seg):
            d=(seg[0]-F.ms)%12
            return {11:('sade',1),0:('sade',2),1:('sade',3),3:('kantak',0),7:('ashtam',0)}.get(d)
        lo=s.now-dt.timedelta(days=365*12); hi_=s.now+dt.timedelta(days=365*25); raw=[]
        for seg in S['segs']:
            k=ph_of(seg)
            if not k or seg[2]<max(lo,s.c.local) or seg[1]>hi_: continue
            if k[0]=='sade': nm=s.t(SADE_PH[k[1]][0],SADE_PH[k[1]][1]); ef=s.t(SADE_PH[k[1]][2],SADE_PH[k[1]][3])
            else: nm=s.t(DHAIYA[k[0]][0],DHAIYA[k[0]][1]); ef=s.t(DHAIYA[k[0]][2],DHAIYA[k[0]][3])
            nm+=f" · {s.sg(seg[0])}"
            st0=max(seg[1],s.c.local)
            if raw and raw[-1][0]==nm and raw[-1][2]==st0:
                raw[-1][2]=seg[2]
            else:
                raw.append([nm,st0,seg[2],ef])
        raw.sort(key=lambda r:r[1])
        for r in raw:
            if r[1]<=s.now<r[2]: nowi=len(rows)
            rows.append((r[0],f"{dmy(r[1])} – {dmy(r[2])}",r[3]))
        if S['kind']:
            k=S['kind']
            if k[0]=='sade':
                sp=S['now']; v=s.t(f"वर्तमान में साढ़ेसाती का {SADE_PH[k[1]][0]} चल रहा है; यह निरंतर अवधि {dl_(s,sp[0])} से {dl_(s,sp[1])} तक है।",f"Sade sati is running now, {SADE_PH[k[1]][1].lower()}; this uninterrupted window runs from {dl_(s,sp[0])} to {dl_(s,sp[1])}."); ok=False
            else:
                v=s.t(f"वर्तमान में {DHAIYA[k[0]][0]} चल रही है ({dl_(s,S['cur'][2])} तक)।",f"{DHAIYA[k[0]][1]} is running now (until {dl_(s,S['cur'][2])})."); ok=False
        else:
            ns=S['next']; dn=S['dhaiya_next']
            v=s.t("वर्तमान में साढ़ेसाती अथवा ढैया नहीं चल रही है।","Neither sade sati nor dhaiya is running now."); ok=True
            if dn: 
                sg_,kk=dn[0]; v+=' '+s.t(f"अगली {DHAIYA[kk[0]][0]} {dl_(s,sg_[1])} से है।",f"The next {DHAIYA[kk[0]][1]} begins on {dl_(s,sg_[1])}.")
            if ns: v+=' '+s.t(f"अगली साढ़ेसाती {dl_(s,ns[0])} से आरंभ होगी।",f"The next sade sati begins on {dl_(s,ns[0])}.")
        if S['last'] and not S['kind']:
            v+=' '+s.t(f"पिछली सक्रिय अवधि {dmy(S['last'][1])} को समाप्त हो चुकी है।",f"The last active sade sati window ended on {dmy(S['last'][1])}.")
        saral=s.t("शनि की साढ़ेसाती परिश्रम, अनुशासन एवं धैर्य का समय है; इसे भय का कारण न मानें। जीवन में प्रायः दो-तीन बार साढ़ेसाती आती है और बहुत से लोग इसी समय में मज़बूत नींव बनाते हैं।",
                  "Sade sati is a period of hard work, discipline and patience; do not treat it as a cause for fear. It usually comes two or three times in life, and many people build strong foundations during it.")
        suj=s.t(f"शनिवार को {REMEDY['Saturn'][1][0]}; {REMEDY['Saturn'][0][0]}।",f"On Saturdays, {REMEDY['Saturn'][1][1].replace('On Saturdays, ','')}; {s.lc(REMEDY['Saturn'][0][1])}.")
        return dict(formal=formal,verdict=v,ok=ok,rows=rows,now=nowi,saral=saral,sujhav=suj)
    # ====================================================== dasha
    def dasha_text(s,p):
        F=s.F; fnk=F.fn.get(p,'node')
        own=F.owns(p)
        t=s.t(f"{s.pl(p)} {s.hw(F.h_of(p))} में है{(' एवं ' + s.j(lordn(h,'hi') for h in own) + ' है') if own else ''}; ",f"{s.pl(p)} sits in the {s.hw(F.h_of(p))}{(' and is the ' + s.j(lordn(h,'en') for h in own)) if own else ''}; ")
        t+=s.t(FN[fnk])+s.t('। ','. ')
        t+=s.t(f"इस अवधि में {s.j(s.sh(h) for h in dict.fromkeys([F.h_of(p)]+own))} के विषय प्रमुख रहते हैं: ",f"In this period the themes of {s.j(s.sh(h) for h in dict.fromkeys([F.h_of(p)]+own))} come to the fore: ")+s.t(PH[p][F.h_of(p)-1])+s.t('।','.')
        return t
    def dasha(s):
        F=s.F; md=F.cur_md; ad=F.cur_ad; pd=F.cur_pd; items=[]
        past=[k for k in F.mds() if F.T[k][1]<=s.now]
        if past: items.append((s.t('बीती महादशाएँ','Past mahadashas'),s.t(f"जन्म से अब तक {s.j(s.pl(k[0]) for k in past)} की महादशाएँ बीत चुकी हैं; उनके विषय जीवन के आधार बन चुके हैं।",f"Since birth the mahadashas of {s.j(s.pl(k[0]) for k in past)} have passed; their themes are now part of your foundation.")))
        a,b=F.T[md]
        items.append((s.t(f"वर्तमान महादशा: {s.pl(md[0])} ({dmy(a)} – {dmy(b)})",f"Current mahadasha: {s.pl(md[0])} ({dmy(a)} – {dmy(b)})"),s.dasha_text(md[0])))
        a,b=F.T[ad]
        items.append((s.t(f"वर्तमान अंतर्दशा: {s.dasha_name(ad)} ({dmy(a)} – {dmy(b)})",f"Current antardasha: {s.dasha_name(ad)} ({dmy(a)} – {dmy(b)})"),
                      s.dasha_text(ad[1])+' '+s.t(f"वर्तमान प्रत्यंतर {s.dasha_name(pd)} {dmy(F.T[pd][1])} तक है।",f"The current pratyantar {s.dasha_name(pd)} runs until {dmy(F.T[pd][1])}.")))
        up=[k for k in F.ads_between(F.T[ad][1],s.now+dt.timedelta(days=365*6)) if F.T[k][0]>=F.T[ad][1]][:3]
        for k in up:
            a,b=F.T[k]
            items.append((s.t(f"आगामी अंतर्दशा: {s.dasha_name(k)} ({dmy(a)} – {dmy(b)})",f"Upcoming antardasha: {s.dasha_name(k)} ({dmy(a)} – {dmy(b)})"),s.dasha_text(k[1])))
        nm=[k for k in F.mds() if F.T[k][0]>=F.T[md][1]]
        if nm:
            k=nm[0]; a,b=F.T[k]
            items.append((s.t(f"अगली महादशा: {s.pl(k[0])} ({dmy(a)} – {dmy(b)})",f"Next mahadasha: {s.pl(k[0])} ({dmy(a)} – {dmy(b)})"),s.dasha_text(k[0])))
        fnad=F.fn.get(ad[1],'node')
        saral=s.t(f"अभी {s.pl(md[0])} की बड़ी दशा में {s.pl(ad[1])} का छोटा दौर चल रहा है। {('यह समय अवसरों वाला है; इसका पूरा लाभ लें।' if fnad in ('benefic','yogakaraka') else 'यह समय मेहनत और धैर्य माँगता है; जल्दबाज़ी से बचें।')}",
                  f"You are in {s.pl(md[0])}'s major period with a shorter {s.pl(ad[1])} sub-period. {('This is a time of opportunity; make full use of it.' if fnad in ('benefic','yogakaraka') else 'This time asks for effort and patience; avoid haste.')}")
        suj=s.t(f"{dmy(F.T[ad][1])} तक {s.j(s.sh(h) for h in dict.fromkeys([F.h_of(ad[1])]+F.owns(ad[1])))} के विषयों पर ध्यान दें; दशा स्वामी {s.pl(ad[1])} के लिए: {REMEDY[ad[1]][0][0]}।",
                f"Until {dmy(F.T[ad][1])}, focus on {s.j(s.sh(h) for h in dict.fromkeys([F.h_of(ad[1])]+F.owns(ad[1])))}; for the dasha lord {s.pl(ad[1])}: {REMEDY[ad[1]][0][1]}.")
        return dict(items=items,saral=saral,sujhav=suj)
    # ====================================================== life phases
    def stage(s,a0,a1):
        m=(a0+a1)/2
        for lim,hi,en in ((12,'बाल्यकाल','Childhood'),(20,'किशोरावस्था एवं शिक्षा','Adolescence and education'),(30,'युवावस्था एवं आधार-निर्माण','Youth and building foundations'),
                          (45,'करियर एवं गृहस्थी का विस्तार','Career and family growth'),(60,'परिपक्वता एवं स्थायित्व','Maturity and stability'),(200,'अनुभव एवं मार्गदर्शन','Experience and guidance')):
            if m<lim: return s.t(hi,en)
    def phases(s):
        F=s.F; rows=[]; segs=[]; names={}
        end_life=s.c.local+dt.timedelta(days=365.2425*86)
        for k in F.mds():
            a,b=F.T[k]
            if a>end_life: break
            st='past' if b<=s.now else ('present' if a<=s.now<b else 'future')
            a0,a1=s.age_at(max(a,s.c.local)),s.age_at(b)
            nm=f"{s.stage(a0,min(a1,86))} ({s.pl(k[0])} {s.t('महादशा','mahadasha')})"
            txt=s.dasha_text(k[0])
            if st=='past': txt=s.t("भूतकाल का चरण: ये संभावित विषय रहे, निश्चित घटनाएँ नहीं। ","A past phase: these were likely themes, not fixed events. ")+txt
            if st=='present':
                ad=F.cur_ad; txt+=' '+s.t(f"अभी {s.dasha_name(ad)} अंतर्दशा चल रही है।",f"The {s.dasha_name(ad)} antardasha is running now.")
            ag=s.t(f"{int(a0)} से {int(a1)} वर्ष",f"age {int(a0)} to {int(a1)}") if a1<86 else s.t(f"{int(a0)} वर्ष से आगे",f"age {int(a0)} onwards")
            rows.append((nm,f"{dmy(max(a,s.c.local))} – {dmy(b)}",ag,txt,st))
            segs.append((k[0],fyear(max(a,s.c.local)),fyear(b),st)); names[k[0]]=s.pl(k[0])
        suj=s.t("बीते चरणों से मिली सीख को वर्तमान दशा के अवसरों में लगाएँ; आने वाले चरणों के लिए अभी से कौशल एवं बचत की तैयारी करें।","Apply the lessons of past phases to the opportunities of the current dasha; prepare skills and savings now for the phases ahead.")
        return dict(rows=rows,segs=segs,names=names,sujhav=suj)
    # ====================================================== bhagyoday
    def bhagya(s):
        F=s.F; L9=F.lord(9); age=BHAGYA_AGE[L9]; yr=s.c.local.year+age
        good=[k for k in F.mds() if k[0] in (L9,F.LL,F.lord(5)) or F.fn.get(k[0])=='yogakaraka']
        fut=[k for k in good if F.T[k][1]>s.now]
        fr=[s.lord_line(9), s.planet_core(L9), s.sav_line(9),
            s.t(f"परंपरा में नवमेश {s.pl(L9)} होने पर भाग्योदय का संकेत लगभग {age} वर्ष की आयु ({yr} के आसपास) से माना जाता है।",f"Tradition links a {s.pl(L9)} 9th lord with a rise in fortune from about age {age} (around {yr}).")]
        if fut:
            k=fut[0]; a,b=F.T[k]
            fr.append(s.t(f"दशा के अनुसार भाग्य को विशेष बल {s.pl(k[0])} महादशा ({dmy(max(a,s.now))} – {dmy(b)}) में मिलता है।",f"By dasha, fortune gets special support in the {s.pl(k[0])} mahadasha ({dmy(max(a,s.now))} – {dmy(b)})."))
        return dict(key='bhagya',title=s.t('भाग्योदय विचार','Rise of fortune'),formal=fr,
            saral=(s.t("भाग्य स्वयं के प्रयास एवं अच्छे आचरण से खुलता है; पिता, गुरु एवं बड़ों का आशीर्वाद यहाँ बहुत काम आता है।","Fortune opens through your own effort and good conduct; the blessings of father, teachers and elders help a great deal here.") if F.h_of(L9)==9 else
                   s.t(f"भाग्य का दरवाज़ा {s.sh(F.h_of(L9))} के रास्ते खुलता है; पिता, गुरु एवं बड़ों का आशीर्वाद यहाँ बहुत काम आता है।",f"Fortune opens through {s.sh(F.h_of(L9))}; the blessings of father, teachers and elders help a great deal here.")),
            sujhav=s.t(f"{s.t(DAY[L9])} को {REMEDY[L9][0][0]}।",f"On {s.t(DAY[L9])}s, {s.lc(REMEDY[L9][0][1])}."))
    # ====================================================== gochar: 2-year dates
    def tr_text(s,nm,sg):
        hm=(sg-s.F.ms)%12
        if s.child and nm in CHILD_TR: return CHILD_TR[nm][hm][0 if s.hi else 1]
        return TR[nm][hm][0 if s.hi else 1] if nm in TR else ''
    def dates(s):
        F=s.F; end=s.now+dt.timedelta(days=730); out=[]
        ad=F.cur_ad; a,b=F.T[ad]
        out.append((f"{dmy(a)} – {dmy(b)}",s.t(f"{s.dasha_name(ad)} अंतर्दशा (वर्तमान)",f"{s.dasha_name(ad)} antardasha (current)"),s.dasha_text(ad[1])))
        ev=[]
        for k in F.ads_between(s.now,end):
            if F.T[k][0]>s.now: ev.append((F.T[k][0],'ad',k))
        for nm,t,s0,s1 in F.ingress_list(s.now,end):
            if nm=='Ketu': continue
            ev.append((t,'tr',(nm,s0,s1)))
        for t,kind,d in sorted(ev,key=lambda x:x[0]):
            if kind=='ad':
                out.append((dmy(t),s.t(f"{s.dasha_name(d)} अंतर्दशा आरंभ",f"{s.dasha_name(d)} antardasha begins"),s.dasha_text(d[1])))
            else:
                nm,s0,s1=d
                rx=s.t(' (वक्री गति से वापसी)',' (retrograde return)') if (s1-s0)%12==11 and nm!='Rahu' else ''
                hm=(s1-F.ms)%12+1
                out.append((dmy(t),s.t(f"{s.pl(nm)} का {s.sg(s1)} में प्रवेश{rx}",f"{s.pl(nm)} enters {s.sg(s1)}{rx}"),
                            s.t(f"जन्म कुंडली के {s.hw((s1-F.lag)%12+1)} एवं चंद्र से {s.od(hm)} भाव में गोचर: ",f"Transit through the natal {s.hw((s1-F.lag)%12+1)}, {s.od(hm)} from the Moon: ")+s.tr_text(nm,s1)+s.t('।','.')))
        cur={nm:F.sign_at(nm,s.now) for nm in ('Jupiter','Saturn','Rahu')}
        intro=s.t(f"गोचर फल (ग्रहों का वर्तमान भ्रमण) में आगामी दो वर्षों की मुख्य दशा-परिवर्तन एवं राशि-परिवर्तन की तिथियाँ दी गई हैं। वर्तमान में "+s.j(f"{s.pl(nm)} {s.sg(sg)} ({s.hw((sg-F.lag)%12+1)})" for nm,sg in cur.items())+" में भ्रमण कर रहे हैं।",
                  "Transit results list the main dasha changes and sign changes of the next two years. At present "+s.j(f"{s.pl(nm)} is in {s.sg(sg)} ({s.hw((sg-F.lag)%12+1)})" for nm,sg in cur.items())+".")
        suj=s.t("अनुकूल गोचर में नए काम आरंभ करें; कठोर गोचर में पुराने कामों को पूरा करने एवं बचत पर ध्यान दें।","Start new work under favourable transits; under tougher transits focus on finishing old work and on savings.")
        return dict(intro=intro,items=out[:14],sujhav=suj)
    # ====================================================== yearly (5 years)
    def yearly(s):
        F=s.F; out=[]; y0=s.now.year+1
        for y in range(y0,y0+5):
            mid=dt.datetime(y,7,1)
            ads=[k for k in F.ads_between(dt.datetime(y,1,1),dt.datetime(y,12,31,23))]
            ju=F.sign_at('Jupiter',mid); sa=F.sign_at('Saturn',mid)
            jh=(ju-F.ms)%12; fav=TR['Jupiter'][jh][2]; sfav=TR['Saturn'][(sa-F.ms)%12][2]
            age=int(s.age_at(mid))
            dtext=s.t(f"दशा: {s.j(s.dasha_name(k) for k in ads)}।",f"Dasha: {s.j(s.dasha_name(k) for k in ads)}.")
            lead=ads[-1] if ads else F.cur_ad
            body=dtext+' '+s.t(f"गुरु {s.sg(ju)} में (चंद्र से {s.od(jh+1)}): {s.tr_text('Jupiter',ju)}। शनि {s.sg(sa)} में (चंद्र से {s.od((sa-F.ms)%12+1)}): {s.tr_text('Saturn',sa)}।",
                               f"Jupiter in {s.sg(ju)} ({s.od(jh+1)} from the Moon): {s.tr_text('Jupiter',ju)}. Saturn in {s.sg(sa)} ({s.od((sa-F.ms)%12+1)} from the Moon): {s.tr_text('Saturn',sa)}.")
            tone=('good' if fav and sfav else 'care' if not fav and not sfav else 'mixed')
            tip={'good':s.t("नए आरंभ एवं विस्तार के लिए अच्छा वर्ष।","A good year for new starts and expansion."),'mixed':s.t("योजना बनाकर चलें; जो काम हाथ में हैं उन्हें पूरा करें।","Go with a plan; finish what is in hand."),'care':s.t("संयम, बचत एवं स्वास्थ्य को प्राथमिकता दें।","Prioritise restraint, savings and health.")}[tone]
            if s.child: tip={'good':s.t("सीखने एवं नई गतिविधियों के लिए अच्छा वर्ष।","A good year for learning and new activities."),'mixed':s.t("नियमित पढ़ाई एवं खेल का संतुलन रखें।","Keep a steady balance of study and play."),'care':s.t("दिनचर्या, नींद एवं पढ़ाई में स्थिरता रखें; धैर्य से साथ दें।","Keep routine, sleep and study steady; support the child patiently.")}[tone]
            out.append((str(y),s.t(f"आयु लगभग {age}–{age+1} वर्ष",f"age about {age}–{age+1}"),body,tip))
        saral=s.t("हर वर्ष का स्वभाव अलग है: अच्छे वर्षों में आगे बढ़ें और कठिन वर्षों में नींव मज़बूत करें।","Each year has its own character: move ahead in good years and strengthen foundations in harder ones.")
        suj=s.t("हर वर्ष के आरंभ में अपना लक्ष्य लिखें और इस पृष्ठ के सुझाव से मिलाएँ।","At the start of each year, write down your goal and compare it with the tip on this page.")
        return dict(items=out,saral=saral,sujhav=suj,y0=y0)
    # ====================================================== shubh samay, VS, focus, upay, gems, conclusion
    def shubh(s):
        F=s.F; win_end=s.now+dt.timedelta(days=365*5)
        ads=[k for k in F.ads_between(s.now,win_end)]
        if s.child:
            A=[(s.t('शिक्षा एवं परीक्षा','Studies and exams'),(4,5,9),('Mercury','Jupiter')),(s.t('खेल, कला एवं प्रतिभा','Sports, arts and talents'),(3,5),('Mars','Venus')),
               (s.t('नई गतिविधि या कोर्स आरंभ','Starting a new activity or course'),(1,3,11),('Sun','Mercury')),(s.t('पारिवारिक यात्रा','Family travel'),(3,9,12),('Rahu','Moon'))]
        else: A=[(s.t('करियर एवं कार्य','Career and work'),(10,11),('Sun','Saturn','Mercury')),(s.t('धन एवं निवेश-योजना','Money and savings plans'),(2,11),('Jupiter','Venus')),
                 (s.t('भूमि, भवन, वाहन','Property and vehicles'),(4,),('Mars','Venus')),(s.t('शिक्षा एवं कौशल','Education and skills'),(4,5,9),('Mercury','Jupiter')),
                 (s.t('यात्रा एवं विदेश','Travel and abroad'),(3,9,12),('Rahu',))]
        ads=[k for k in ads if (F.T[k][1]-max(F.T[k][0],s.now)).days>=60]
        if not s.child: A.insert(1,(s.t('विवाह एवं संबंध','Marriage and relationships'),(7,),('Venus','Jupiter')))
        rows=[]
        for nm,hs,ks in A:
            best=[k for k in ads if (F.h_of(k[1]) in hs or any(h in hs for h in F.owns(k[1])) or k[1] in ks) and F.fn.get(k[1],'node')!='malefic'][:2]
            if not best: best=[k for k in ads if F.h_of(k[1]) in hs or any(h in hs for h in F.owns(k[1]))][:1]
            when='; '.join(f"{s.dasha_name(k)}: {dmy(max(F.T[k][0],s.now))} – {dmy(F.T[k][1])}" for k in best) or s.t('नियमित प्रयास','steady effort')
            basis=s.t(f"{s.j(s.od(h) for h in hs)} भाव एवं {s.j(s.pl(p) for p in ks)}",f"{s.j(s.od(h) for h in hs)} house(s) and {s.j(s.pl(p) for p in ks)}")
            rows.append((nm,when,basis))
        return dict(formal=s.t("शुभ समय-संकेत अगले पाँच वर्षों की अंतर्दशाओं से निकाले गए हैं: जिस ग्रह का संबंध किसी विषय के भाव या कारक से है, उसकी अंतर्दशा उस विषय के लिए अनुकूल मानी जाती है।","These windows come from the antardashas of the next five years: a sub-period whose planet is linked to an area's house or significator is favourable for that area."),
                    rows=rows,saral=s.t("बड़े काम इन समयों में शुरू करें तो साथ अधिक मिलता है; बाकी समय में भी मेहनत व्यर्थ नहीं जाती।","Big steps started in these windows get more support; effort at other times is never wasted."),
                    sujhav=s.t("किसी भी बड़े आरंभ के लिए शुभ मुहूर्त भी देख लें।","For any major beginning, also check an auspicious muhurta."))
    def vs(s):
        F=s.F; sc={h:F.house_score(h) for h in range(1,13)}
        care=sorted(sc,key=lambda h:sc[h])[:3]; good=sorted(sc,key=lambda h:-sc[h])[:3]
        CH=CARE_C if s.child else CARE_H
        a=[s.t(f"{s.ar(h)} ({s.od(h)} भाव): {CH[h][0]}",f"{s.ar(h).capitalize()} ({s.od(h)} house): {CH[h][1]}") for h in care]
        b=[s.t(f"{s.ar(h)} ({s.od(h)} भाव): स्वाभाविक बल एवं अवसर",f"{s.ar(h).capitalize()} ({s.od(h)} house): natural strength and opportunity") for h in good]
        return (a,b),s.t("हर संघर्ष के सामने एक अवसर रखें: अपनी ताक़त वाले क्षेत्र से कमज़ोर क्षेत्र को सहारा दें।","Set an opportunity against each struggle: let your strong areas support the weaker ones.")
    def upay(s):
        F=s.F; pl_=[]
        for p in [F.cur_md[0],F.cur_ad[1]]+sorted(PL[:7],key=lambda p:F.strong(p))[:2]:
            if p not in pl_: pl_.append(p)
        pl_=pl_[:3]
        items=[]
        for i,lab in enumerate((s.t('आचार','Conduct'),s.t('दान','Charity'),s.t('जप','Chanting'))):
            for p in pl_:
                txt=REMEDY[p][i][0 if s.hi else 1]
                items.append((f"{lab} · {s.pl(p)}",txt))
        return dict(formal=s.t(f"उपाय वर्तमान दशा-स्वामियों एवं अपेक्षाकृत कमज़ोर ग्रहों ({s.j(s.pl(p) for p in pl_)}) के लिए, आचार → दान → जप के क्रम में दिए गए हैं। आचार सबसे प्रभावी उपाय है।",
                               f"Remedies are given for the current dasha lords and relatively weak planets ({s.j(s.pl(p) for p in pl_)}), in the order conduct → charity → chanting. Conduct is the most effective remedy."),
                    items=items,sujhav=s.t("एक साथ सब उपाय न करें; एक उपाय चुनकर 40 दिन नियम से करें।","Do not do all remedies at once; pick one and keep it for 40 days."))
    def gems(s):
        F=s.F
        if s.child:
            return dict(formal=s.t("बच्चों के लिए रत्न धारण की परंपरागत सलाह नहीं दी जाती; ग्रह-बल बढ़ाने के लिए आचार एवं सेवा पर्याप्त है।","Gemstones are not traditionally advised for children; conduct and service are enough to strengthen the planets."),
                        sub=[(s.t(GEM[F.LL]),s.t(f"लग्नेश {s.pl(F.LL)} का रत्न; केवल जानकारी हेतु, वयस्क होने पर पुनः विचार करें।",f"Gem of the lagna lord {s.pl(F.LL)}; for information only, review in adulthood."))],
                        verdict=s.t("अभी कोई रत्न आवश्यक नहीं।","No gemstone is needed now."),ok=True,caution=s.cau('gem'),
                        saral=s.t("बच्चे को रत्न नहीं, अच्छी आदतें और प्यार चाहिए।","A child needs good habits and love, not gemstones."),sujhav=s.t("रत्न की जगह बच्चे के साथ सप्ताह में एक दिन सेवा का छोटा काम करें।","Instead of a gem, do a small act of service with the child once a week."))
        cand=[]
        for h in (1,9,5):
            p=F.lord(h)
            if p in cand: continue
            P=F.P[p]; bad=P['house'] in DUSTHANA or (P['dig']=='debilitated' and not F.nb(p)) or any(x in (6,8,12) for x in F.owns(p) if h!=1)
            cand.append(p) if not bad else None
        avoid=[p for p in PL[:7] if F.fn[p]=='malefic']
        sub=[(s.t(GEM[p]),s.t(f"{s.j(lordn(h,'hi') for h in F.owns(p))} {s.pl(p)} ({s.hw(F.h_of(p))}, {s.dg(F.P[p]['dig'])})",f"{s.pl(p)}, the {s.j(lordn(h,'en') for h in F.owns(p))} ({s.hw(F.h_of(p))}, {s.dg(F.P[p]['dig'])})")) for p in cand]
        if avoid: sub.append((s.t('न पहनें','Avoid'),s.t(f"{s.j(s.t(GEM[p]) for p in avoid)} (कार्यात्मक रूप से कठोर ग्रह: {s.j(s.pl(p) for p in avoid)})",f"{s.j(s.t(GEM[p]) for p in avoid)} (functionally harsh planets: {s.j(s.pl(p) for p in avoid)})")))
        v=(s.t(f"मुख्य विकल्प: {s.t(GEM[cand[0]])} ({s.pl(cand[0])})।",f"Main option: {s.t(GEM[cand[0]])} ({s.pl(cand[0])}).") if cand else s.t("इस कुंडली में कोई रत्न आवश्यक नहीं; उपाय पर्याप्त हैं।","No gemstone is needed for this chart; remedies are enough."))
        return dict(formal=s.t("रत्न केवल उन ग्रहों के लिए विचारणीय हैं जो कुंडली में शुभ भावों के स्वामी हों एवं दुःस्थान (षष्ठ, अष्टम, द्वादश) में न हों; कठोर ग्रहों के रत्न नहीं पहने जाते।",
                                   "Gemstones are considered only for planets that rule auspicious houses and are not in the 6th, 8th or 12th; gems of harsh planets are not worn."),
                    sub=sub,verdict=v,ok=bool(cand),caution=s.cau('gem_adult'),
                    saral=s.t("रत्न ज़रूरी नहीं है; पहनना हो तो पहले जाँच कराएँ।","A gemstone is not essential; if you wish to wear one, get it checked first."),
                    sujhav=s.t("रत्न से पहले उसी ग्रह का आचार-उपाय 40 दिन करके देखें।","Before a gem, try the same planet's conduct remedy for 40 days."))
    def focus(s):
        F=s.F; ad=F.cur_ad[1]; hs=list(dict.fromkeys([F.h_of(ad)]+F.owns(ad)))
        out=[s.t(f"{s.ar(h)} ({s.od(h)} भाव): वर्तमान अंतर्दशा का मुख्य क्षेत्र",f"{s.ar(h).capitalize()} ({s.od(h)} house): the main area of the current antardasha") for h in hs[:3]]
        care=[h for h in range(1,13) if F.level(h)=='care'][:2]
        out+= [s.t(f"{s.ar(h)}: सावधानी एवं धैर्य",f"{s.ar(h).capitalize()}: care and patience") for h in care]
        return out
    def parents(s):
        F=s.F
        L=[s.t(f"लग्नेश {s.pl(F.LL)} की प्रकृति के अनुसार बच्चे की ऊर्जा को सही दिशा दें: {REMEDY[F.LL][0][0]}।",f"Guide the child's energy along the nature of the lagna lord {s.pl(F.LL)}: {s.lc(REMEDY[F.LL][0][1])}."),
           s.t("तुलना न करें; छोटी सफलताओं की प्रशंसा करें।","Do not compare; praise small successes."),
           s.t("सोने, खाने एवं पढ़ने का समय तय रखें; स्क्रीन-समय सीमित रखें।","Keep fixed times for sleep, meals and study; limit screen time."),
           s.t(f"सबसे मज़बूत क्षेत्र ({s.j(s.sh(h) for h in sorted(range(1,13),key=lambda h:-F.house_score(h))[:2])}) में अवसर दें।",f"Give opportunities in the strongest areas ({s.j(s.sh(h) for h in sorted(range(1,13),key=lambda h:-F.house_score(h))[:2])})."),
           s.t("स्वास्थ्य के किसी भी प्रश्न पर बाल-रोग विशेषज्ञ की सलाह ही अंतिम है।","On any health question, the paediatrician's advice is final.")]
        return L,s.t("कुंडली बच्चे का स्वभाव समझने का साधन है, उसकी सीमा तय करने का नहीं।","A chart is a tool to understand a child's nature, not to set limits on it.")
    def conc(s,Y):
        F=s.F; good=[h for h in range(1,13) if F.level(h)=='good']
        p1=s.t(f"{s.NM} की कुंडली में {s.j(s.sh(h) for h in good[:4])} के क्षेत्र विशेष रूप से बलवान हैं।",f"{s.NM}'s chart is especially strong in {s.j(s.sh(h) for h in good[:4])}.")
        if Y: p1+=' '+s.t(f"{s.j(list(dict.fromkeys(_f(YOGA[k][0]) for k,_ in Y))[:3])} जैसे योग इसे और सहारा देते हैं।",f"Yogas such as {s.j(list(dict.fromkeys(_f(YOGA[k][1]) for k,_ in Y))[:3])} add further support.")
        p2=s.t(f"वर्तमान {s.dasha_name(F.cur_ad)} दशा में धैर्य एवं सही योजना से आगे बढ़ें; कठिन समय स्थायी नहीं होता और हर दौर कुछ सिखाकर जाता है।",f"In the current {s.dasha_name(F.cur_ad)} period, move forward with patience and a good plan; hard times do not last, and every phase teaches something.")
        p3=s.t("यह पत्रिका मार्गदर्शन है, भाग्य का अंतिम निर्णय नहीं। परिश्रम, सदाचार एवं बड़ों का आशीर्वाद सबसे बड़े उपाय हैं। शुभमस्तु।","This report is guidance, not a final verdict on fate. Effort, good conduct and the blessings of elders are the greatest remedies. May all be well.")
        return [p1,p2,p3]
    def ek(s,Y):
        F=s.F; sc={h:F.house_score(h) for h in range(1,13)}
        top=sorted(sc,key=lambda h:-sc[h])[:3]; low=sorted(sc,key=lambda h:sc[h])[:3]
        st=[s.t(f"{s.ar(h)} ({s.od(h)} भाव)",f"{s.ar(h).capitalize()} ({s.od(h)} house)") for h in top]
        if Y: st[2]=s.t(f"{_f(YOGA[Y[0][0]][0])} एवं अन्य शुभ योग",f"{_f(YOGA[Y[0][0]][1])} and other yogas")
        CH=CARE_C if s.child else CARE_H
        ca=[s.t(f"{s.ar(h)} ({s.od(h)} भाव): {CH[h][0]}",f"{s.ar(h).capitalize()} ({s.od(h)} house): {CH[h][1]}") for h in low]
        return dict(strengths=st,cares=ca,saral=s.t("ताक़त का पूरा उपयोग करें और सावधानी वाले विषयों में जल्दबाज़ी न करें।","Use your strengths fully and avoid haste where care is advised."),
                    days=s.j(s.t(DAY[p]) for p in dict.fromkeys([F.LL,LORD[F.ms],F.lord(9)])),colors=s.j(s.t(COLOR[p]) for p in dict.fromkeys([F.LL,F.lord(9),F.lord(5)])))
    # ====================================================== all
    def build(s):
        X={}
        X['R']=s.opening(); X['G'],X['graha_sujhav']=s.grahas(); X['B'],X['bhava_sujhav']=s.bhavas()
        X['TOPIC']=s.topics(); X['yoga'],Y=s.yogas()
        X['DOSHA'],X['dosha_intro'],X['dosha_extra']=s.doshas()
        X['SADE']=s.sade(); X['DASHA']=s.dasha(); X['PHASES']=s.phases(); X['bhagya']=s.bhagya()
        X['DATES']=s.dates(); X['YEARLY']=s.yearly(); X['SHUBH']=s.shubh(); X['VS'],X['vs_sujhav']=s.vs()
        X['UPAY']=s.upay(); X['GEMS']=s.gems(); X['FOCUS']=s.focus(); X['CONC']=s.conc(Y); X['EK']=s.ek(Y)
        if s.child: X['PARENTS']=s.parents()
        return X
def dl_(s,d): return dlong(d,s.L)
def build_X(F,L,name_hi,name_en,gender='M'): return Gen(F,L,name_hi,name_en,gender).build()
