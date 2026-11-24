"""English rendering of the fixed V3 template text (labels, table heads, library notes).
Order: exact phrase table D -> structural regex rules -> token substitution (W) -> transliteration of any leftover word."""
import re, os
from .engine import SIGNS_HI, NAK_HI, PL_HI, AB_HI, AB, NAK
from kundali.lex import SIGN_EN, MON_EN, MON_HI, ORD_HI, ORD_EN
from kundali.translit import d2l
DEVC='\u0900-\u097F'
EN_PAGE=[('"पृष्ठ "','"Page "'),('निजी पत्रिका · PRIVATE','PRIVATE'),('शुभम केडिया, ज्योतिषी','Shubham Kedia, Astrologer'),
 ('खंड 1 · जन्म पत्रिका','Part 1 · Birth chart'),('खंड 2 · कुंडली फल','Part 2 · Chart reading'),('खंड 3 · तकनीकी परिशिष्ट','Part 3 · Technical appendix'),('content:"आरंभ"','content:"Front matter"')]

# ---------- token map harvested from the (hi, en) pairs in the engine / library ----------
W={}
_here=os.path.dirname(__file__)
for fn in ('engine.py','heads_v3.py','lex.py','guna.py'):
    try: src=open(os.path.join(_here,fn),encoding='utf-8').read()
    except OSError: continue
    for hi,en in re.findall(r"\('([^'\n]*[\u0900-\u097F][^'\n]*)',\s*'([A-Za-z][^'\n]*)'\)",src):
        W.setdefault(hi,en)
for a,b in zip(SIGNS_HI,SIGN_EN): W[a]=b
for a,b in zip(NAK_HI,NAK): W[a]=b
for k,v in PL_HI.items(): W[v]=k
for a,b in zip(MON_HI,MON_EN): W[a]=b
for a,b in zip(ORD_HI,ORD_EN): W[a]=b
W.update({'फरवरी':'February','मार्गशीर्ष':'Margashirsha','पौष':'Pausha','माघ':'Magha','फाल्गुन':'Phalguna','चैत्र':'Chaitra','वैशाख':'Vaishakha',
 'ज्येष्ठ':'Jyeshtha','आषाढ़':'Ashadha','श्रावण':'Shravana','भाद्रपद':'Bhadrapada','आश्विन':'Ashwin','कार्तिक':'Kartika',
 'प्रतिपदा':'Pratipada','द्वितीया':'Dwitiya','तृतीया':'Tritiya','चतुर्थी':'Chaturthi','पंचमी':'Panchami','षष्ठी':'Shashthi','सप्तमी':'Saptami',
 'अष्टमी':'Ashtami','नवमी':'Navami','दशमी':'Dashami','एकादशी':'Ekadashi','द्वादशी':'Dwadashi','त्रयोदशी':'Trayodashi','चतुर्दशी':'Chaturdashi',
 'पूर्णिमा':'Purnima','अमावस्या':'Amavasya','शुक्ल':'Shukla','कृष्ण':'Krishna','पक्ष':'paksha',
 'रविवार':'Sunday','सोमवार':'Monday','मंगलवार':'Tuesday','बुधवार':'Wednesday','गुरुवार':'Thursday','शुक्रवार':'Friday','शनिवार':'Saturday',
 'विष्टि (भद्रा)':'Vishti (Bhadra)','विष्टि':'Vishti','बव':'Bava','बालव':'Balava','कौलव':'Kaulava','तैतिल':'Taitila','गर':'Gara','वणिज':'Vanija',
 'उत्तरायण':'Uttarayana','दक्षिणायन':'Dakshinayana','उत्तर':'north','दक्षिण':'south','पूर्व':'East','पश्चिम':'West',
 'वसंत':'Vasanta','ग्रीष्म':'Grishma','वर्षा':'Varsha','शरद':'Sharad','हेमंत':'Hemanta','शिशिर':'Shishira',
 'मंगला':'Mangala','पिंगला':'Pingala','धान्या':'Dhanya','भ्रामरी':'Bhramari','भद्रिका':'Bhadrika','उल्का':'Ulka','सिद्धा':'Siddha','संकटा':'Sankata',
 'आदि':'Adi','मध्य':'Madhya','अंत्य':'Antya','देव':'Deva','मनुष्य':'Manushya','राक्षस':'Rakshasa',
 'अग्नि':'Fire','पृथ्वी':'Earth','वायु':'Air','जल':'Water','स्वर्ण':'Gold','रजत':'Silver','ताम्र':'Copper','लौह':'Iron',
 'घंटे':'hrs','घटी':'ghati','पल':'pal','विपल':'vipal','वर्ष':'years','मास':'month','दिन':'days','आयु':'age','चरण':'pada',
 'लग्न':'Ascendant','भाव':'House','ग्रह':'Planet','राशि':'Sign','नक्षत्र':'Nakshatra','अंश':'Degree','स्वामी':'lord',
 'भविष्य':'future','भूत':'past','वर्तमान':'current','अभी':'now','आरंभ':'Start','समाप्ति':'End','शुभ':'favourable','सावधानी':'caution','मिश्रित':'mixed',
 'उच्च':'Exalt','नीच':'Debil','स्वराशि':'own sign','मूलत्रिकोण':'moolatrikona','मित्र':'friend','शत्रु':'enemy','अतिमित्र':'great friend','अतिशत्रु':'great enemy',
 'वक्री':'retrograde','अस्त':'combust','मार्गी':'direct','एवं':'and','और':'and','से':'from','में':'in','का':'of','की':'of','के':'of',
 'जन्म':'Birth','दशा':'dasha','महादशा':'Mahadasha','अंतर्दशा':'Antardasha','प्रत्यंतर':'Pratyantar','अंतर':'Antar',
 'मेष':'Aries','सम':'neutral'})
AB_EN={v:AB[k] for k,v in AB_HI.items()}
AB_EN.setdefault('ल','As')

# ---------- exact phrases ----------
D={}
def _add(txt):
    for line in txt.strip('\n').split('\n'):
        if '\t' in line:
            a,b=line.split('\t',1); D[a.strip()]=b.strip()
from .i18n_phr import PHR, GL
_add(PHR)
for _k,(_t,_d) in GL.items():
    D.setdefault(_k,_t)
    try:
        from .heads_v3 import GLOSSARY as _G
    except Exception: _G=[]
    for _a,_b in _G:
        if _a==_k: D[_b]=_d

for k,v in AB_EN.items(): D.setdefault(k,v)

def _wre(keys):
    keys=sorted(keys,key=len,reverse=True)
    return re.compile(r'(?<![%s])(%s)(?![%s])'%(DEVC,'|'.join(map(re.escape,keys)),DEVC))
_WRE=_wre([k for k in W if len(k)>=2 or k in ('ल',)])
def words(s):
    s=_WRE.sub(lambda m:W[m.group(1)],s)
    s=re.sub(r'(?<![%s])उ\.'%DEVC,'N',s); s=re.sub(r'(?<![%s])द\.'%DEVC,'S',s)
    s=re.sub(r'(?<![%s])पू\.'%DEVC,'E',s); s=re.sub(r'(?<![%s])प\.'%DEVC,'W',s)
    return s
def dur(s):
    s=re.sub(r'(\d+) व (\d+) मा (\d+) दि',r'\1y \2m \3d',s)
    s=re.sub(r'(\d+) व (\d+) मा',r'\1y \2m',s)
    s=re.sub(r'(\d+) वर्ष (\d+) मास (\d+) दिन',r'\1 y \2 m \3 d',s)
    s=re.sub(r'\((\d+) व\)',r'(\1 y)',s)
    s=re.sub(r'(\d+) वर्ष',lambda m:m.group(1)+(' year' if m.group(1)=='1' else ' years'),s)
    s=re.sub(r'(\d+) घटी (\d+) पल (\d+) विपल',r'\1 gh \2 pal \3 vipal',s)
    s=re.sub(r'\(व\)','(R)',s); s=re.sub(r'\(अ\)','(C)',s)
    for a,b in zip(MON_HI,MON_EN): s=re.sub(r'(\d+) %s (\d{4})'%a,r'\1 %s \2'%b,s)
    return s
LEFT=[]
def leftover(s):
    if re.search('[%s]'%DEVC,s): LEFT.append(s)
    return re.sub(r'[%s]+'%DEVC,lambda m:d2l(m.group(0)).capitalize() if not re.fullmatch(r'[\u0964\u0965]+',m.group(0)) else '.',s)

RULES=[]
def rule(p):
    def deco(f): RULES.append((re.compile(p,re.S),f)); return f
    return deco
@rule(r'^(\d+(?:\.\d+)*\.?)\s+(.+)$')
def _num(m):
    if dur(m.group(0))!=m.group(0): return None
    return m.group(1)+' '+tr_text(m.group(2))
@rule(r'^:\s*(.+)$')
def _def(m): return ': '+tr_text(m.group(1))
@rule(r'^(.+?) →$')
def _arrow(m): return tr_text(m.group(1))+' →'
@rule(r'^(.+?)\s*\((व|अ)\)$')
def _rv(m): return tr_text(m.group(1))+(' (R)' if m.group(2)=='व' else ' (C)')
@rule(r'^वर्तमान योगिनी \((.+)\) की अंतर्दशाएँ$')
def _yog(m): return f'Antardashas of the current Yogini ({W.get(m.group(1),d2l(m.group(1)))})'
@rule(r'^· जन्मकालीन दशा: (.+) · नारंगी पंक्ति = वर्तमान$')
def _jd(m): return f'· Dasha at birth: {words(m.group(1))} · orange row = current'
@rule(r'^षड्बल पायजेहोरा से; अनुपात 1 से ऊपर = आवश्यक बल से अधिक। सबसे बलवान ग्रह: (.+)।$')
def _sb(m): return f'Shadbala from PyJHora; ratio above 1 = more than the required strength. Strongest planet: {words(m.group(1))}.'
@rule(r'^राहु/केतु मध्यम नोड से। स्पष्ट \(ट्रू\) नोड लेने पर \(जैसे पाराशर्स लाइट में\) ये वर्ग बदलते हैं: (.+)।$')
def _tn(m): return f'Rahu/Ketu from the mean node. With the true node (as in Parashara\'s Light) these vargas change: {words(m.group(1))}.'
@rule(r'^घात चक्र परंपरागत रूप से सावधानी के दिन बताता है; इन दिनों में बड़े निर्णय सोच-समझकर लें। यह डरने की बात नहीं है। \(चंद्र राशि (\S+) की यह पंक्ति (.+)।\)$')
def _gh(m):
    src={'पाराशर्स लाइट 6.1 की छपी पत्रिका से मिलाई गई है':"has been checked against a printed Parashara's Light 6.1 chart",
         'दो प्रकाशित पंचांग-तालिकाओं से मिलाई गई है (दोनों में यह पंक्ति एक जैसी है)':'has been checked against two published almanac tables (both give the same row)',
         'दो प्रकाशित पंचांग-तालिकाओं से मिलाई गई है':'has been checked against two published almanac tables',
         'दो प्रकाशित पंचांग-तालिकाओं से मिलाई गई है (घात चंद्र किसी तालिका में सिंह व किसी में वृश्चिक है)':'has been checked against two published almanac tables (the ghaat Moon is Leo in one table and Scorpio in the other)',
         'मानक पंचांग-तालिका से है':'is from the standard almanac table'}.get(m.group(2),words(m.group(2)))
    return f'The ghaat chakra traditionally marks days for extra care; take big decisions on these days after careful thought. There is nothing to fear. (This row for Moon sign {W.get(m.group(1),m.group(1))} {src}.)'
@rule(r'^भाव बदलने वाले ग्रह: (.+)$')
def _bc(m): return 'Planets that change house: '+words(m.group(1))
@rule(r'^शुभम केडिया, ज्योतिषी · निजी पत्रिका, संस्करण 3 · तैयार: (.+)$')
def _ft(m): return 'Shubham Kedia, Astrologer · private report, version 3 · prepared: '+dur(m.group(1))
@rule(r'^\(नक्षत्र के चारों: (.+)\)$')
def _nm(m): return "(the nakshatra's four syllables: "+', '.join(_syl(x) for x in m.group(1).split(','))+')'
@rule(r'^(.+?) – चरण (\d)$')
def _np(m): return tr_text(m.group(1))+' – pada '+m.group(2)
@rule(r'^(\d{4}) · मास (.+)$')
def _vs(m): return m.group(1)+' · month '+words(m.group(2))
@rule(r'^(.+) \(समाप्ति (.+)\)$')
def _ke(m): return tr_text(m.group(1))+' (ends '+tr_text(m.group(2))+')'
@rule(r'^आयु (.+)$')
def _age(m): return 'age '+dur(m.group(1))

def _syl(x):
    r=d2l(x.strip()).lower()
    for a,b in (('aa','a'),('ee','i'),('oo','u')): r=r.replace(a,b)
    return r.capitalize()
def tr_text(s,svg=False):
    s=s.strip()
    if not re.search('[%s]'%DEVC,s): return s
    if svg:
        mm=re.fullmatch(r'([%s]+)((?:\((?:व|अ)\))*)'%DEVC,s)
        if mm and mm.group(1) in AB_EN:
            return AB_EN[mm.group(1)]+mm.group(2).replace('(व)','(R)').replace('(अ)','(C)')
        return s
    if s in D: return D[s]
    for rx,f in RULES:
        m=rx.match(s)
        if m:
            r=f(m)
            if r is not None: return r
    if s in W: return W[s]
    r=words(dur(s))
    return leftover(r)
def untranslated(s):
    """True if any part of s fell through to the transliteration fallback (used by tests)."""
    LEFT.clear(); tr_text(s); return bool(LEFT)
