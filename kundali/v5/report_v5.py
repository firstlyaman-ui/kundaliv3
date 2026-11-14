"""V5 report (V4 look + 2-source gate + couple section): same look as V3, plain everyday language, enriched with checked rules from the V4 rule base
(kundali/v5/kb_v5.json, sources stripped). Where the rule base has no rule, the V3 reading is reused in plain words.
Rule wording follows the confidence of each rule: two-source rules are stated, single-source and soften rules are
said softly, disagreeing rules show both views in one line. Never-print rules are never printed."""
import json, os, re, datetime as dt
from ..report import Lg, compute, norm_input, make_P, WebReport, _fix_caution, PILL
from ..interp.gen import build_X
from .refguard import find_refs
from ..render_v3 import css, h2, h3, saral, sujhav, caution, verdict, khand, kv, table, north_chart_v3, om_ornament, MAROON
from ..heads_v3 import chart_items_v3
from ..engine import PL, LORD, NAK_HI, SIGNS_HI, VY
from ..lex import PL_EN, SIGN_EN, NAK_EN, MON_EN, ORD_EN
from .. import i18n, guna as _guna
from .plain_planets import P as PTXT
from .plain_lords import P as LTXT
from . import plain_v3 as PV
from .plain_misc import YOGA, HSV, CHSU, NAK as NTXT, MD_FAV, MD_UNFAV, AD_JUP, AD_FROM

KB = json.load(open(os.path.join(os.path.dirname(__file__), 'kb_v5.json')))
KB.update(json.load(open(os.path.join(os.path.dirname(__file__), 'kb_couple.json'))))
# 2-source gate: id -> [number of distinct supporting works, texts disagree (0/1)]. Built from the private research files.
GATE = json.load(open(os.path.join(os.path.dirname(__file__), 'kb_gate.json')))
STRICT2 = True   # print only points backed by two independent works; V3 prose (not yet checked against two works) is not printed
def ok2(i):
    if os.environ.get('V4_GATE_DROP_LORDS') and i.startswith('LORD-'): return False   # measurement only: report without lord-in-house points
    return (not STRICT2) or (GATE.get(i, [0, 0])[0] >= 2 and KB.get(i, {}).get('use', 'ok') != 'omit')
def views2(i): return bool(GATE.get(i, [0, 0])[1])   # couple-section rules (same fields, sources kept private)
P2 = {'Sun':'सूर्य','Moon':'चंद्रमा','Mars':'मंगल','Mercury':'बुध','Jupiter':'गुरु','Venus':'शुक्र','Saturn':'शनि','Rahu':'राहु','Ketu':'केतु'}
ORD_HI_N = ['पहला','दूसरा','तीसरा','चौथा','पाँचवाँ','छठा','सातवाँ','आठवाँ','नौवाँ','दसवाँ','ग्यारहवाँ','बारहवाँ']
ORD_HI = ['पहले','दूसरे','तीसरे','चौथे','पाँचवें','छठे','सातवें','आठवें','नौवें','दसवें','ग्यारहवें','बारहवें']
AREA = {1:('आप ख़ुद: शरीर और स्वभाव','yourself: body and nature'),2:('पैसा, परिवार और बोली','money, family and speech'),
        3:('हिम्मत, भाई-बहन और मेहनत','courage, siblings and effort'),4:('माँ, घर, सवारी और मन का सुख','mother, home, vehicles and peace of mind'),
        5:('बुद्धि, पढ़ाई और संतान','intelligence, studies and children'),6:('सेहत, विरोधी और मुकाबला','health, opponents and competition'),
        7:('शादी और साझेदारी','marriage and partnership'),8:('अचानक बदलाव और छिपी बातें','sudden changes and hidden matters'),
        9:('भाग्य, पिता और धर्म','fortune, father and faith'),10:('काम-काज और नाम','work, career and reputation'),
        11:('कमाई, फ़ायदा और दोस्त','income, gains and friends'),12:('खर्च, दूर की यात्रा और नींद','expenses, distant travel and sleep')}
STATE = {'exalted':('अपनी सबसे अच्छी हालत में','at its very best'),'moolatrikona':('अपनी बहुत अच्छी हालत में','in a very good state'),
         'own':('अपने ही घर में','in its own sign'),'great friend':('दोस्त के घर में','in a friendly sign'),'friend':('दोस्त के घर में','in a friendly sign'),
         'neutral':('सामान्य हालत में','in an ordinary state'),'enemy':('थोड़ी असहज हालत में','in a less comfortable sign'),
         'great enemy':('थोड़ी असहज हालत में','in a less comfortable sign'),'debilitated':('कमज़ोर हालत में','in a weak state')}
GOOD_H = (1,4,5,7,9,10,11); HARD_H = (6,8,12); KEN = (1,4,7,10); TRI = (1,5,9)
GENTLE = ('Jupiter','Venus','Mercury','Moon')

# ------------------------------------------------------------------ banned words (README section 8.9, extended)
BANNED_HI = ['लग्न','लग्नेश','दशम','सप्तम','अष्टम','षष्ठ','द्वादश','एकादश','नवम','पंचम','चतुर्थ','तृतीय','द्वितीय','अतः','संस्करण',
             'केंद्र','त्रिकोण','भाव','भावेश','महादशा','अंतर्दशा','प्रत्यंतर','नवांश','उच्च','नीच','स्वराशि','कारक','योगकारक','मूलत्रिकोण',
             'नक्षत्र','विंशोत्तरी','योगिनी','गोचर','वक्री','दुःस्थान','परिहार','श्लोक','अध्याय','ग्रंथ:','⚖','✓','शास्त्रीय']
BANNED_EN = ['lagna','ascendant','mahadasha','antardasha','dasha','pratyantar','nakshatra','navamsha','navamsa','kendra','trikona','exalted','debilitat',
             'moolatrikona','yogakaraka','karaka','bhava','malefic','benefic','retrograde','combust','vimshottari','yogini','transit','verse','chapter',
            'swiss','ephemeris','lahiri','jhora','pyjhora','dusthana','parihar']
_DEV = '\u0900-\u097F'
def banned_in(text):
    """Return the banned words found in plain text (HTML tags removed). Hindi words match on Devanagari word boundaries."""
    t = re.sub(r'<style.*?</style>|<script.*?</script>', ' ', text, flags=re.S)
    t = re.sub(r'<[^>]+>', ' ', t)
    hits = []
    for w in BANNED_HI:
        if re.search(rf'(?<![{_DEV}]){re.escape(w)}(?![{_DEV}])', t) if re.match(rf'[{_DEV}]', w) else (w in t): hits.append(w)
    low = t.lower()
    for w in BANNED_EN:
        if re.search(rf'\b{re.escape(w)}', low): hits.append(w)
    hits += find_refs(t)                      # book / author / translator names and chapter-verse cites (hashed list)
    if '<sup' in text: hits.append('<sup')
    return hits
FALLBACK_EXTRA = re.compile(r'\bhouses?\b|mahapurusha|महापुरुष|ashtakavarga|अष्टकवर्ग|सर्वाष्टक|\bguna milan\b', re.I)
def _jargon(x): return bool(banned_in(x) or FALLBACK_EXTRA.search(x))
def plainify(s):
    """V3 fallback text: drop bracketed bits and sentences that carry jargon; '' if nothing plain is left."""
    if not s: return ''
    s = re.sub(r'\s*\(([^()]*)\)', lambda m: '' if _jargon(m.group(1)) else m.group(0), s)
    parts = re.split(r'(?<=[।.;!?])\s+', s)
    keep = [re.sub(r'(?<!\S)((?:\S+\s+){1,3})\1', r'\1', p) for p in parts if p.strip() and not _jargon(p)]
    return ' '.join(keep).strip()
def _plain_pair(hi, en):
    a, b = plainify(hi), plainify(en)
    return (a, b) if a and b else ('', '')
plain_pair = _plain_pair

# ------------------------------------------------------------------ rule wording
IMPER = re.compile(r'^(be|keep|look|take|stay|spend|make|move|pay|drop|control|guard|decide|plan|avoid|do|give|protect|focus)\b', re.I)
class Rules:
    def __init__(s): s.used = []
    def get(s, i):
        e = KB[i]; assert e['use'] != 'omit', i; s.used.append(i); return e
    def ok(s, i): return ok2(i)
    def say(s, i, hi, en):
        """Frame a clause by the rule's confidence. Points that fail the 2-source gate return empty text."""
        if not ok2(i): return ('', '')
        e = dict(s.get(i)); e['conf'] = 'conflicting' if (STRICT2 and views2(i)) else e['conf']
        if STRICT2 and GATE.get(i, [0])[0] >= 2 and e['conf'] == 'single': e['conf'] = 'agreed'
        if IMPER.match(en):   # advice-style clause: keep it as advice
            if e['conf'] == 'conflicting':
                return (f'पुराने ग्रंथों में इस पर दो राय हैं, पर एक राय के अनुसार यह स्थिति ध्यान माँगती है: {hi}।', f'The old texts hold two views on this, but by one view this placement calls for care: {en}.')
            if e['conf'] == 'single' or e['use'] == 'soften':
                return (f'ऐसा माना जाता है कि यह स्थिति थोड़ा ध्यान माँगती है: {hi}।', f'It is believed that this placement calls for a little care: {en}.')
            return (f'पुराने ग्रंथों के अनुसार यह स्थिति ध्यान माँगती है: {hi}।', f'According to the old texts, this placement calls for care: {en}.')
        if e['conf'] == 'conflicting':
            return (f'पुराने ग्रंथों में इस पर दो राय हैं। एक राय के अनुसार {hi}; दूसरी राय इससे अलग बात कहती है, इसलिए इसे पक्की बात न मानें।',
                    f'The old texts hold two views on this. By one view, {en}; the other view says something different, so do not treat this as certain.')
        if e['conf'] == 'single' or e['use'] == 'soften':
            return (f'ऐसा माना जाता है कि {hi}।', f'It is believed that {en}.')
        return (f'पुराने ग्रंथ कहते हैं कि {hi}।', f'The old texts say that {en}.')
    def soft(s, i, hi, en):
        if not ok2(i): return ('', '')
        s.get(i); return (f'ऐसा माना जाता है कि {hi}।', f'It is believed that {en}.')

def two_views(both, one_hi, one_en):
    if both: return ('पुराने ग्रंथों में इसकी शर्तों पर दो राय हैं; आपकी कुंडली दोनों राय पर पूरी उतरती है।','The old texts hold two views on its conditions; your chart meets both.')
    return (f'पुराने ग्रंथों में इसकी शर्तों पर दो राय हैं; आपकी कुंडली सिर्फ़ एक राय पर पूरी उतरती है ({one_hi}), दूसरी पर नहीं।',
            f'The old texts hold two views on its conditions; your chart meets only one of them ({one_en}), not the other.')

# ------------------------------------------------------------------ Manglik (2-source version)
BENEFIC = ('Jupiter', 'Venus', 'Mercury')
def manglik_v4(V, F, c, T, P_, caution_, RU):
    """Mars in the 1st, 12th, 4th, 7th or 8th from the rising sign; lighter when a gentle planet joins or looks at Mars."""
    h = V.hh('Mars'); on = h in (1, 4, 7, 8, 12)
    ben = [q for q in BENEFIC if V.conj('Mars', q) or (q in F.P and h in F.aspects(q))]
    o = ''
    if on:
        o += P_((f'मंगल उगती राशि से {ORD_HI[h-1]} हिस्से में है। पुराने ग्रंथ पहली, चौथी, सातवीं, आठवीं और बारहवीं जगह के मंगल को “मांगलिक” कहते हैं।',
                 f'Mars is in the {ORD_EN[h-1]} part from the rising sign. The old texts call Mars in the 1st, 4th, 7th, 8th or 12th place “Manglik”.'), 'KB:MR-KUJA-01 (2 works) + fact:engine')
        RU.get('MR-KUJA-01') if 'MR-KUJA-01' in KB else None
        if ben:
            o += P_((f'पर {", ".join(P2[q] for q in ben)} मंगल के साथ है या उस पर नज़र डालता है; पुराने ग्रंथों के अनुसार शुभ ग्रह का ऐसा साथ इसका असर कम कर देता है।',
                     f'But {", ".join(PL_EN[q] for q in ben)} is with Mars or looks at it; according to the old texts such support from a gentle planet reduces its effect.'), 'KB:MR-KUJA-05 (2 works) + fact:engine')
            RU.get('MR-KUJA-05') if 'MR-KUJA-05' in KB else None
        o += P_(('पुराने ग्रंथ यह भी कहते हैं कि अगर दोनों जीवनसाथियों की कुंडली में ऐसा ही मंगल हो, तो यह बात लागू नहीं होती।', 'The old texts also say that if both partners have such a Mars, this does not apply.'), 'KB:MR-KUJA-04 (2 works)')
        RU.get('MR-KUJA-04') if 'MR-KUJA-04' in KB else None
    else:
        o += P_((f'मंगल उगती राशि से {ORD_HI[h-1]} हिस्से में है, जो पुराने ग्रंथों की “मांगलिक” वाली जगहों (पहली, चौथी, सातवीं, आठवीं, बारहवीं) में नहीं है।',
                 f'Mars is in the {ORD_EN[h-1]} part from the rising sign, which is not one of the “Manglik” places of the old texts (1st, 4th, 7th, 8th, 12th).'), 'KB:MR-KUJA-01 (2 works) + fact:engine')
    o += P_(('एक दूसरी, क्षेत्रीय राय में पहली की जगह दूसरी जगह गिनी जाती है और गिनती चंद्रमा और शुक्र से भी की जाती है; यह पत्रिका पुरानी सूची मानती है।',
             'A second, regional view counts the 2nd place instead of the 1st and also counts from the Moon and Venus; this report follows the older list.'), 'two views: MANGLIK-DEF view B (modern work: 2nd,4th,7th,8th,12th from rising sign or Moon; not applied)')
    o += caution_(('इससे डरने की ज़रूरत नहीं है। शादी तय करते समय दोनों की पूरी कुंडली साथ मिलाकर देखें।', 'There is no need to fear this. When fixing a marriage, read both full charts together.'))
    return o

# ------------------------------------------------------------------ chart facts (plain)
class V4:
    def __init__(s, F):
        s.F = F; s.c = F.c; s.R = Rules()
    def sg(s, p): return s.F.P[p]['sign']
    def hh(s, p): return s.F.P[p]['house']
    def dig(s, p): return s.F.P[p]['dig']
    def frm(s, a, b): return (s.sg(b) - s.sg(a)) % 12 + 1
    def from_moon(s, p): return s.frm('Moon', p)
    def lord(s, h): return s.F.lord(h)
    def d9(s, p):
        try: return s.c.varga_dignity(p, 9)
        except Exception: return ''
    def well(s, p): return s.hh(p) in GOOD_H and s.dig(p) != 'debilitated'          # documented reading of "well placed"
    def hard(s, p): return s.hh(p) in HARD_H or s.dig(p) == 'debilitated' or s.F.P[p]['combust']   # reading of "afflicted"
    def conj(s, p, q): return p != q and s.sg(p) == s.sg(q)
    def aspected(s, p, by):
        return any(q != p and q not in ('Rahu','Ketu') and s.hh(p) in s.F.aspects(q) for q in by)
    def waxing(s): return (s.c.pos['Moon'] - s.c.pos['Sun']) % 360 < 180
    # ---------- yogas straight from the rule conditions
    def yogas(s):
        F = s.F; out = []
        for y, p in (('YOGA-RUCHAKA','Mars'),('YOGA-BHADRA','Mercury'),('YOGA-HAMSA','Jupiter'),('YOGA-MALAVYA','Venus'),('YOGA-SASA','Saturn')):
            if s.dig(p) in ('own','exalted','moolatrikona') and s.hh(p) in KEN: out.append((y, None))
        J = 'Jupiter'; jm = s.from_moon(J)
        gk_a = (s.hh(J) in KEN or jm in KEN) and (any(s.conj(J, q) for q in ('Venus','Mercury','Moon')) or s.aspected(J, ('Venus','Mercury','Moon'))) \
               and s.dig(J) not in ('debilitated','enemy','great enemy') and not F.P[J]['combust']
        gk_b = jm in KEN
        if gk_a or gk_b: out.append(('YOGA-GAJAKESARI', ('both' if gk_a and gk_b else 'a' if gk_a else 'b')))
        ex_m = ('Sun','Rahu','Ketu','Moon')
        m2 = [q for q in PL if q not in ex_m and s.from_moon(q) == 2]; m12 = [q for q in PL if q not in ex_m and s.from_moon(q) == 12]
        if m2 and m12: out.append(('YOGA-DURUDHARA', None))
        elif m2: out.append(('YOGA-SUNAPHA', None))
        elif m12: out.append(('YOGA-ANAPHA', None))
        else:
            with_moon = [q for q in PL if q not in ex_m and s.conj('Moon', q)]
            moon_kendra = s.hh('Moon') in KEN
            ken_any = any(s.hh(q) in KEN for q in PL if q not in ex_m)
            a_forms = not (moon_kendra or with_moon)               # with the recorded cancellations
            b_forms = a_forms and not ken_any                       # stricter definition
            if a_forms: out.append(('YOGA-KEMADRUMA', 'both' if b_forms else 'a'))
        ben3 = ('Mercury','Jupiter','Venus')
        adh = {h: [q for q in ben3 if s.from_moon(q) == h] for h in (6,7,8)}
        if all(adh.values()): out.append(('YOGA-ADHI', 'full'))
        elif any(adh.values()): out.append(('YOGA-ADHI', 'partial'))
        ex_s = ('Moon','Rahu','Ketu','Sun')
        s2 = [q for q in PL if q not in ex_s and s.frm('Sun', q) == 2]; s12 = [q for q in PL if q not in ex_s and s.frm('Sun', q) == 12]
        if s2 and s12:
            if all(q in ben3 for q in s2 + s12): out.append(('YOGA-UBHAYACHARI', None))
        elif s2 and all(q in ben3 for q in s2): out.append(('YOGA-VESI', None))
        elif s12 and all(q in ben3 for q in s12): out.append(('YOGA-VASI', None))
        t1 = [q for q in PL if s.hh(q) == 10]; t2 = [q for q in PL if s.from_moon(q) == 10]
        only = lambda L: bool(L) and all(q in ben3 for q in L)
        am_a = only(t1) or only(t2); am_b = any(q in ben3 for q in t1 + t2)
        if am_a or am_b: out.append(('YOGA-AMALA', 'both' if am_a and am_b else 'a' if am_a else 'b'))
        L9 = s.lord(9); LL = s.lord(1)
        lk_a = s.hh(L9) in KEN and s.dig(L9) in ('own','exalted','moolatrikona') and F.strong(LL) >= 1
        lk_b = all(s.hh(q) in (1,4,5,7,9,10) and s.dig(q) in ('own','exalted','moolatrikona') for q in {L9, 'Venus'})
        if lk_a or lk_b: out.append(('YOGA-LAKSHMI', 'both' if lk_a and lk_b else 'a' if lk_a else 'b'))
        pairs = s.raja_pairs()
        if pairs: out.append(('YOGA-KENDRA-TRIKONA-RAJA', pairs))
        ms = s.frm('Sun', 'Moon'); kind = 'kendra' if ms in KEN else 'panaphara' if ms in (2,5,8,11) else 'apoklima'
        out.append(('YOGA-CHANDRA-SURYA', kind))
        if s.frm('Jupiter', 'Moon') in HARD_H and s.hh('Moon') not in KEN: out.append(('YOGA-SAKATA', None))
        nb = s.neecha()
        if nb: out.append(('YOGA-NEECHABHANGA', nb))
        hsv = s.hsv()
        if hsv: out.append(('YOGA-HARSHA-SARALA-VIMALA', hsv))
        l2, l12 = [q for q in PL if s.hh(q) == 2 and q in ben3], [q for q in PL if s.hh(q) == 12 and q in ben3]
        if any(s.hh(q) == 1 for q in ben3) or (l2 and l12): out.append(('YOGA-SUBHA', None))
        return out
    def raja_pairs(s):
        bad = lambda p: any(h in (3,6,11) for h in s.F.owns(p))
        ken = {h: s.lord(h) for h in (1,4,7,10)}; tri = {h: s.lord(h) for h in (1,5,9)}
        found = []
        for kh, kp in ken.items():
            for th, tp in tri.items():
                if kp == tp or bad(kp) or bad(tp): continue
                rel = None
                if LORD[s.sg(kp)] == tp and LORD[s.sg(tp)] == kp: rel = 'exchange'
                elif s.conj(kp, tp) and s.hh(kp) in KEN + TRI: rel = 'together'
                elif (s.sg(kp) - s.sg(tp)) % 12 == 6 and kp not in ('Rahu','Ketu') and tp not in ('Rahu','Ketu'): rel = 'facing'
                elif s.hh(tp) in KEN or s.hh(kp) in TRI: rel = 'placed'
                if rel and (kp, tp) not in [(a, b) for a, b, _ in found] and (tp, kp) not in [(a, b) for a, b, _ in found]: found.append((kp, tp, rel))
        return found[:3]
    def neecha(s):
        from ..engine import EXALT
        res = []
        for p in ('Sun','Moon','Mars','Mercury','Jupiter','Venus','Saturn'):
            if s.dig(p) != 'debilitated': continue
            ds = s.sg(p); lord = LORD[ds]; ex_lord = [q for q in PL[:7] if EXALT[q] == ds]
            k = lambda q: q != p and (s.hh(q) in KEN or s.from_moon(q) in KEN)
            c1 = k(lord); c2 = any(k(q) for q in ex_lord)
            if c1 or c2: res.append((p, 'both' if c1 and c2 else 'one'))
        return res
    def hsv(s):
        res = []
        for nm, h in (('Harsha', 6), ('Sarala', 8), ('Vimala', 12)):
            a = s.hh(s.lord(h)) in HARD_H                                   # reading 1: that lord in 6/8/12
            b = any(s.hh(s.lord(x)) == h for x in (6, 8, 12))                # reading 2: a lord of 6/8/12 in that house
            if a or b: res.append((nm, 'both' if a and b else 'a' if a else 'b'))
        return res
    # ---------- main and sub periods
    def md_fav(s, p):
        d = s.dig(p); h = s.hh(p); good_d = d in ('exalted','moolatrikona','own')
        if p == 'Sun': return good_d or h in KEN + (11,) or any(s.conj('Sun', s.lord(x)) for x in (9, 10))
        if p == 'Moon': return s.waxing() and s.well('Moon')
        if p == 'Mars': return good_d or (h in KEN + (11, 2) and d != 'debilitated')
        if p == 'Rahu': return good_d or s.well('Rahu')
        if p == 'Jupiter':
            n9 = s.d9('Jupiter') in ('own','exalted','moolatrikona')
            a = good_d or h in (10, 5, 9) or n9; b = good_d or h in (1,4,5,7,9,10,11) or n9
            return 'both' if a and b else 'a' if a else 'b' if b else False
        if p == 'Saturn': return good_d or d in ('friend','great friend') or s.d9('Saturn') in ('own','exalted') or h in (3, 11)
        if p == 'Mercury': return good_d or d in ('friend','great friend') or h in (11, 5, 9)
        if p == 'Ketu': return good_d or h in (1,4,5,7,9,10,11) or LORD[s.sg('Ketu')] in GENTLE
        if p == 'Venus': return good_d or h in KEN + TRI
    def md_text(s, p):
        """(hi, en, tone) for a main period of planet p; tone in good/care/mixed."""
        R = s.R; fav = s.md_fav(p)
        if fav and ok2(f'MD-{p.upper()}-FAV'):
            i = f'MD-{p.upper()}-FAV'
            if p == 'Jupiter' and fav != 'both':
                R.get(i); one = ('जिसमें गुरु का कुंडली की मज़बूत जगहों में होना भी गिना गया है','which also counts Jupiter in the strong places of the chart') if fav == 'b' else ('जो कुछ ही जगहों को गिनती है','which counts only a few places')
                hi, en = two_views(False, *one)
                return (hi + f' उस राय के अनुसार इस समय {MD_FAV[p][0]}।', en + f' By that view, in this period {MD_FAV[p][1]}.', 'good')
            if p == 'Jupiter':
                R.get(i); vh, ve = two_views(True, '', '')
                return vh + f' पुराने ग्रंथ कहते हैं कि इस समय {MD_FAV[p][0]}।', ve + f' The old texts say that in this period {MD_FAV[p][1]}.', 'good'
            hi, en = R.say(i, f'इस समय {MD_FAV[p][0]}', f'in this period {MD_FAV[p][1]}')
            return hi, en, 'good'
        i = f'MD-{p.upper()}-UNFAV'
        if i in KB and s.hard(p) and ok2(i):
            if p == 'Jupiter':
                a = s.hh(p) in (6, 8); b = s.hh(p) in (8, 12)
                R.get(i)
                if a and b: hi, en = two_views(True, '', '')
                else: hi, en = two_views(False, 'जिसमें गुरु के छठे या आठवें हिस्से में होने की बात है' if a else 'जिसमें गुरु के आठवें या बारहवें हिस्से में होने की बात है',
                                        'about Jupiter in the 6th or 8th part' if a else 'about Jupiter in the 8th or 12th part')
                return hi + f' ऐसा माना जाता है कि {MD_UNFAV[0]}, ख़ास तौर पर शुरू में।', en + f' It is believed that {MD_UNFAV[1]}, mainly at the start.', 'care'
            hi, en = R.soft(i, MD_UNFAV[0], MD_UNFAV[1]); return hi, en, 'care'
        return ('', '', 'mixed')
    def ad_text(s, md, ad):
        """(hi, en, tone) for a sub period."""
        R = s.R
        if md == 'Jupiter':
            J = 'Jupiter'; fj = lambda q: s.frm(J, q)
            cand = []
            if ad == 'Jupiter':
                if s.dig(J) in ('exalted','own','moolatrikona') or s.hh(J) in KEN + TRI: cand.append('AD-JUP-JUPITER-GOOD')
                elif s.dig(J) == 'debilitated' or s.hh(J) in HARD_H: cand.append('AD-JUP-JUPITER-BAD')
            elif ad == 'Saturn':
                if s.dig('Saturn') in ('exalted','own','moolatrikona') or s.hh('Saturn') in KEN + TRI: cand.append('AD-JUP-SATURN-GOOD')
                elif s.hh('Saturn') in HARD_H or fj('Saturn') in HARD_H: cand.append('AD-JUP-SATURN-BAD')
            elif ad == 'Mercury':
                if fj('Mercury') in KEN + (5, 9) or s.dig('Mercury') == 'exalted': cand.append('AD-JUP-MERCURY-GOOD')
                elif any(s.conj('Mercury', q) for q in ('Saturn','Mars','Rahu','Ketu','Sun')) or s.hh('Mercury') in HARD_H: cand.append('AD-JUP-MERCURY-BAD')
            elif ad == 'Ketu':
                if s.well('Ketu'): cand.append('AD-JUP-KETU-GOOD')
            elif ad == 'Venus':
                V = 'Venus'
                bad = fj(V) in HARD_H or s.hh(V) in HARD_H or s.dig(V) == 'debilitated' or s.conj(V, 'Saturn') or s.conj(V, 'Rahu')
                place = s.hh(V) in KEN + TRI + (11,) or s.dig(V) in ('own','moolatrikona')
                va = place and s.aspected(V, ('Jupiter','Mercury','Moon')); vb = place and any(s.conj(V, q) for q in ('Jupiter','Mercury','Moon'))
                g2a = fj(V) in KEN + TRI + (2,); g2b = fj(V) in KEN + (2, 9)
                if bad and not (va or vb or g2a or g2b): cand.append('AD-JUP-VENUS-BAD')
                else:
                    parts_hi, parts_en = [], []
                    for i, a, b in (('AD-JUP-VENUS-GOOD', va, vb), ('AD-JUP-VENUS-GOOD2', g2a, g2b)):
                        if (a or b) and ok2(i):
                            R.get(i); vh, ve = two_views(a and b, 'जिसमें शुक्र पर शुभ ग्रह की नज़र की बात है' if a else 'जिसमें शुक्र के साथ शुभ ग्रह के बैठने की बात है',
                                                       'about a gentle planet looking at Venus' if a else 'about a gentle planet sitting with Venus') if i == 'AD-JUP-VENUS-GOOD' else \
                                     two_views(a and b, 'जो गुरु से शुक्र की कुछ ख़ास जगहें गिनती है' if a else 'जो गुरु से शुक्र की दूसरी ख़ास जगहें गिनती है',
                                               'counting certain places of Venus from Jupiter' if a else 'counting other places of Venus from Jupiter')
                            parts_hi.append(f'{vh} ऐसा माना जाता है कि इस समय {AD_JUP[i][0]}।'); parts_en.append(f'{ve} It is believed that in this period {AD_JUP[i][1]}.')
                    if parts_hi:
                        if bad and ok2('AD-JUP-VENUS-BAD'): R.get('AD-JUP-VENUS-BAD'); parts_hi.append(f'साथ ही, {AD_JUP["AD-JUP-VENUS-BAD"][0]}।'); parts_en.append(f'Also, {AD_JUP["AD-JUP-VENUS-BAD"][1]}.')
                        return ' '.join(parts_hi), ' '.join(parts_en), 'good'
            elif ad == 'Sun':
                if s.well('Sun'): cand.append('AD-JUP-SUN-GOOD')
            elif ad == 'Moon':
                if s.well('Moon'): cand.append('AD-JUP-MOON-GOOD')
            elif ad == 'Mars':
                if fj('Mars') in (8, 12) or (s.dig('Mars') == 'debilitated' and any(s.conj('Mars', q) for q in ('Saturn','Rahu','Ketu','Sun'))): cand.append('AD-JUP-MARS-BAD')
            elif ad == 'Rahu':
                if s.well('Rahu'): cand.append('AD-JUP-RAHU-GOOD')
                elif s.hard('Rahu'): cand.append('AD-JUP-RAHU-BAD')
            if cand and ok2(cand[0]):
                i = cand[0]; hi, en = R.say(i, f'इस समय {AD_JUP[i][0]}' if i.endswith('GOOD') else AD_JUP[i][0], f'in this period {AD_JUP[i][1]}' if i.endswith('GOOD') else AD_JUP[i][1])
                return hi, en, 'good' if i.endswith('GOOD') else 'care'
        if md == ad: return ('', '', 'mixed')
        ok = s.frm(md, ad) not in HARD_H
        hi, en = R.say('DASHA-AD-FROM-MD', f'छोटे समय का ग्रह बड़े समय के ग्रह से अच्छी जगह पर हो तो {AD_FROM[True][0]}, और कठिन जगह पर हो तो {AD_FROM[False][0]}',
                       f'when the sub-period planet sits in a good place from the main-period planet {AD_FROM[True][1]}, and in a difficult place {AD_FROM[False][1]}')
        mine = ('आपकी कुंडली में इस बार जगह अच्छी है।', 'In your chart the place is a good one this time.') if ok else ('आपकी कुंडली में इस बार जगह थोड़ी कठिन है।', 'In your chart the place is a slightly difficult one this time.')
        return hi + ' ' + mine[0], en + ' ' + mine[1], 'good' if ok else 'care'

# ------------------------------------------------------------------ HTML builder
V4_CSS = """
.v4pill{display:inline-block;margin-left:2mm;padding:1mm 3.5mm;border-radius:99px;background:#5E1224;color:#fff;font:700 9.5pt Mukta,sans-serif}
.mat{border-left:3pt solid #B8902F;background:#FFFBF0;padding:2mm 4mm;margin:2.5mm 0;font-size:10.8pt}
.disc{font:9.6pt Mukta,sans-serif;color:#3a2a20;border:0.8pt solid #B8902F;border-radius:2mm;padding:2.5mm 4mm;margin-top:5mm;line-height:1.5}
.kv3note{font:600 10pt Mukta,sans-serif;color:#5E1224;text-align:center;margin-top:3mm}
ul.v4{margin:1.5mm 0 2.5mm 5mm;padding:0} ul.v4 li{margin:0 0 1.6mm}
.v4card{border:0.6pt solid #E3D3B0;border-radius:2mm;padding:1.6mm 3.2mm;margin:1.8mm 0;break-inside:auto;background:#FFFDF8}
.v4card h4{break-after:avoid;margin:0 0 1mm;font:700 11.2pt Martel,serif;color:#5E1224}
.tone-good{color:#2E6B5E;font-weight:700}
.pg-phal{font-size:10.2pt;line-height:1.46}
.pg-phal p.formal{margin:0 0 1.6mm}
.pg-phal h2.h{margin-top:4mm;margin-bottom:2mm}
.pg-phal h3.s{margin:2.4mm 0 1mm;font-size:11.2pt}
.pg-phal .saral,.pg-phal .sujhav{margin:1.6mm 0;padding:1.4mm 3mm;font-size:10pt;line-height:1.45}
.pg-phal .caution{margin:1.2mm 0 2mm}
.cardlist .v4card{break-inside:auto;margin:0 0 1.8mm;padding:1.4mm 3mm}
.cardlist .v4card h4{font-size:10.8pt;break-after:avoid}
.v4card p.formal{margin:0 0 1.2mm}
ul.v4.tight li{margin:0 0 0.8mm}
.five .why{color:#7a6a5e;font-size:9pt}
table.d.five td,table.d.five th{text-align:center;padding:0.8mm 1.2mm}
table.d.five td:first-child,table.d.five td:nth-child(2){text-align:left;white-space:nowrap}
.five .dt,table.d.five .dt{font-size:8.6pt;line-height:1.2}
.legend5{font:9pt Mukta,sans-serif;color:#5b4a42;margin:0 0 2mm}
p.wx{font-size:9.2pt;line-height:1.38;color:#3d3028}
ul.heads{column-count:2;column-gap:6mm;font-size:9.6pt;line-height:1.38;margin-left:4mm}
ul.heads li{break-inside:avoid}
table.d.couple td{font-size:9.4pt;vertical-align:top}.couplewrap{break-before:page}.kv.cpl{display:grid;grid-template-columns:1fr 1fr;gap:3mm 6mm;break-inside:avoid}.kv.cpl svg{width:100%;max-width:70mm;height:auto}
table.d.topics td{font-size:9.6pt;line-height:1.38;vertical-align:top}table.d.topics td:first-child{width:24%}
.v4card.five{break-inside:auto}.tone-care{color:#A35A00;font-weight:700}.tone-mixed{color:#5b4a42;font-weight:700}
"""
DISC_HI = ('<b>ज़रूरी सूचना:</b> यह रिपोर्ट केवल मनोरंजन, मार्गदर्शन और आध्यात्मिक रुचि के लिए है। ज्योतिष एक पारंपरिक विश्वास-पद्धति है; इसके फल प्रमाणित नहीं किए जा सकते और किसी परिणाम की गारंटी नहीं दी जाती। '
           'यह चिकित्सा, कानूनी, वित्तीय या वैवाहिक सलाह नहीं है। उपाय केवल सुझाव हैं। रिपोर्ट ख़रीदना आपका अपना फ़ैसला और जोखिम है। कोई रिफ़ंड नहीं: किसी भी ख़रीद (अपग्रेड सहित) पर रिफ़ंड नहीं दिया जाता।')
DISC_EN = ('<b>Disclaimer:</b> This report is for entertainment, guidance and spiritual interest only. Astrology is a traditional belief system; its results cannot be verified and no outcome is guaranteed. '
           'It is not medical, legal, financial or marital advice. Remedies are suggestions only. Buying the report is your own choice and at your own risk. No refunds: no purchase (including an upgrade) is refundable.')
CONSULT = ('यह कंप्यूटर द्वारा बनी रिपोर्ट है। जीवन के महत्वपूर्ण निर्णयों के लिए किसी योग्य ज्योतिषी से परामर्श अवश्य लें।',
           'This is a computer-generated report. For important life decisions, please consult a qualified astrologer.')

COMPACT = True   # single-person report kept under 20 pages (HI/EN): only the important explanations are printed
def _first(sents, n): return sents[:n] if COMPACT else sents
def build_html_v5(inp, L='en', now=None, computed=None):
    inp = norm_input(inp); now = now or dt.datetime.now()
    c, pj, tr, F = computed or compute(inp, now)
    lg = Lg(L); t = lg.t; g = lg.g
    T = lambda hi, en: g(t(hi, en))
    plain_pair = (lambda h, e: ('', '')) if STRICT2 else _plain_pair     # strict: V3 prose is not printed
    Xh = _fix_caution(build_X(F, 'hi', inp['name_hi'], inp['name_en'], inp['gender']), 'hi')
    Xe = _fix_caution(build_X(F, 'en', inp['name_hi'], inp['name_en'], inp['gender']), 'en')
    R = WebReport(c, pj, tr, None, now, now.date(), lg, Xh, F)
    R.P = make_P(F, R, lg, inp); R.inp = inp
    V = V4(F); RU = V.R
    pl = lambda p: t(P2[p], PL_EN[p])
    sgn = lambda i: t(SIGNS_HI[i], SIGN_EN[i])
    part = lambda h: t(f'{ORD_HI[h-1]} हिस्से ({AREA[h][0]})', f'{ORD_EN[h-1]} part ({AREA[h][1]})')
    TRACE = []; mk = [0]; cur = ['front']; SEEN = set()
    def cs_(n): cur[0] = n
    def rec(src, text):
        ids = RU.used[mk[0]:]; mk[0] = len(RU.used)
        TRACE.append({'section': cur[0], 'source': src, 'kb': ids, 'text': re.sub(r'<[^>]+>', '', text)[:2000]})
    def P_(pair, src='framing'):
        if not (pair and pair[0]): return ''
        rec(src, pair[1]); return f'<p class="formal">{g(t(*pair))}</p>'
    def _w(fn):
        def f(pair, *a, src='framing'):
            if not (pair and pair[0]): return ''
            rec(src, pair[1]); return fn(T(*pair), *a)
        return f
    saral_, sujhav_, caution_, verdict_ = _w(saral), _w(sujhav), _w(caution), _w(verdict)
    def mat_(pair, src='framing'):
        if not (pair and pair[0]): return ''
        rec(src, pair[1]); return '<div class="mat">' + T(*pair) + '</div>'
    def v3p(h, e): return plain_pair(PV.hi(h or ''), PV.en(e or ''))
    def v3para(lh, le, src, cls='formal'):
        """V3 sentences rewritten in plain words; each sentence kept only if both languages stay plain."""
        hs, es = [], []
        for x, y in zip(lh, le):
            a_, b_ = v3p(x, y)
            if a_ and b_ not in SEEN: hs.append(a_); es.append(b_); SEEN.add(b_)
        if not hs: return ''
        rec(src, ' '.join(es)); return f'<p class="{cls}">{T(" ".join(hs), " ".join(es))}</p>'
    d_ = lambda d: f'{d.day:02d}-{d.month:02d}-{d.year}'
    fn_hi, fn_en = inp['name_hi'].split()[0], inp['name_en'].split()[0]
    a = c.avakahada(); nak = a['nak']
    md = F.cur_md[0] if F.cur_md else None; ad = F.cur_ad[1] if F.cur_ad else None
    secn = [0]
    def sec(title_hi, title_en, body, pb=False):
        secn[0] += 1
        return f'<div class="v4sec">{h2(T(title_hi, title_en), secn[0])}{body}</div>'
    # ---------------- cover
    b, it = chart_items_v3(c, 1, 'Asc', markers=False)
    b1 = '' if L == 'en' else '<div class="b1">शुभम केडिया</div>'
    priv = {'hi':'PRIVATE · निजी पत्रिका','en':'PRIVATE · PERSONAL CHART','bi':'PRIVATE · निजी पत्रिका'}[L]
    cover = f'''<div class="cover"><div class="f1"></div><div class="f2"></div><div class="f3"></div><div class="in">
<div class="cv-ganesh">॥ श्री गणेशाय नमः ॥</div><div class="cv-om">{om_ornament(78)}</div>
<div class="cv-jp">{T("जन्म पत्रिका","Janma Patrika · Birth Chart")}</div><div class="cv-name">{R.P["hdr_html"]}</div>
<div class="cv-strip">{R.P["strip"]}</div>
<div class="cv-badges"><span class="cv-pill">{g(PILL[L])}</span><span class="v4pill">{T("V5 · आसान भाषा","V5 · Simple language")}</span></div>
<div class="cv-chart" style="width:92mm">{north_chart_v3(b, it, 300, 300, fs=16, numfs=12)}</div>
<div class="cap" style="margin-top:0">{T(f"जन्म कुंडली · जन्म के समय उगती राशि {SIGNS_HI[c.lagna]} · चंद्र राशि {SIGNS_HI[a['rashi']]}", f"Birth chart · Rising sign {SIGN_EN[c.lagna]} · Moon sign {SIGN_EN[a['rashi']]}")}</div>
<div class="cv-saujanya"><div class="s">{T("सौजन्य","Courtesy")}</div>{b1}<div class="b2">Shubham Kedia</div>
<div class="cv-date">{T(f"दिनांक: {d_(R.PREPARED)}", f"Date: {R.PREPARED.day} {MON_EN[R.PREPARED.month-1]} {R.PREPARED.year}")}</div><div class="cv-private">{g(priv)}</div></div>
</div></div>'''
    # ---------------- at a glance
    fnc = 'FUNC-' + SIGN_EN[c.lagna].upper()
    fe = RU.get(fnc) if ok2(fnc) else KB[fnc]; aus, mal = fe['cond']['auspicious'], fe['cond']['malefic']
    if not ok2(fnc): mal = []
    jn = lambda L_: t(', '.join(P2[p] for p in L_), ', '.join(PL_EN[p] for p in L_))
    gl = [(T('नाम','Name'), T(inp['name_hi'], inp['name_en'])),
          (T('जन्म','Birth'), R.P['strip']),
          (T('जन्म के समय उगती राशि','Rising sign at birth'), sgn(c.lagna)),
          (T('चंद्र राशि','Moon sign'), sgn(a['rashi'])),
          (T('जन्म का तारा','Birth star'), t(NAK_HI[nak], NAK_EN[nak])),
          (T('कुंडली का मुख्य ग्रह','Main planet of the chart'), pl(V.lord(1)))]
    if md: gl.append((T('अभी का समय','Current period'), T(f'{P2[md]} का बड़ा समय, उसमें {P2[ad]} का छोटा समय', f'{PL_EN[md]} main period, {PL_EN[ad]} sub-period')))
    if ok2(fnc): gl.append((T('साथ देने वाले ग्रह','Helpful planets'), jn(aus)))
    ek_hi, ek_en = Xh['EK'], Xe['EK']
    if not STRICT2:   # lucky days/colours: V3 lists, not checked against two works
        gl.append((T('शुभ दिन','Good days'), T(ek_hi['days'], ek_en['days'])))
        gl.append((T('शुभ रंग','Good colours'), T(ek_hi['colors'], ek_en['colors'])))
    strengths = [plain_pair(x, y) for x, y in zip(ek_hi['strengths'], ek_en['strengths'])]
    cares = [plain_pair(x, y) for x, y in zip(ek_hi['cares'], ek_en['cares'])]
    gb = kv(gl); rec('fact:engine (signs, star, periods) + KB:FUNC + V3:EK days/colours', 'at-a-glance table')
    if any(s_[0] for s_ in strengths): gb += f'<div class="kvh">{T("आपकी ताक़त","Your strengths")}</div><ul class="v4">' + ''.join(f'<li>{T(*s_)}</li>' for s_ in strengths if s_[0]) + '</ul>'
    if any(s_[0] for s_ in cares): gb += f'<div class="kvh">{T("ध्यान देने की बातें","Things to watch")}</div><ul class="v4">' + ''.join(f'<li>{T(*s_)}</li>' for s_ in cares if s_[0]) + '</ul>'
    rec('V3:EK strengths/cares', ' | '.join(x[1] for x in strengths + cares if x[0]))
    ekp = plain_pair(ek_hi.get('saral', ''), ek_en.get('saral', ''))
    if ekp[0]: gb += saral_(ekp, src='V3:EK.saral')
    glance = f'<div class="v4sec">{h2(T("एक नज़र में","At a glance"), center=True, id_="glance")}{gb}</div>'
    # ---------------- birth details and charts
    rows = []
    for p in PL:
        d = F.P[p]['dig']; st_ = STATE.get(d, STATE['neutral'])
        rows.append([f'<b>{T(P2[p], PL_EN[p])}</b>', T(SIGNS_HI[V.sg(p)], SIGN_EN[V.sg(p)]), T(f'{ORD_HI_N[V.hh(p)-1]} हिस्सा', f'{ORD_EN[V.hh(p)-1]} part'), T(*st_)])
    loc = c.local
    jbody = kv([(T('नाम','Name'), T(inp['name_hi'], inp['name_en'])), (T('जन्म तिथि','Date of birth'), f'{loc.day:02d}-{loc.month:02d}-{loc.year}'),
                (T('जन्म समय','Time of birth'), f'{loc.hour:02d}:{loc.minute:02d}'), (T('जन्म स्थान','Place of birth'), T(inp['place_hi'], inp['place_en']))])
    mb, mit = chart_items_v3(c, 1, 'Moon', markers=False)
    jbody += (f'<div class="kv"><div><div class="kvh">{T("जन्म कुंडली","Birth chart")}</div>{north_chart_v3(b, it, 300, 300, fs=16, numfs=12)}</div>'
              f'<div><div class="kvh">{T("चंद्र कुंडली","Moon chart")}</div>{north_chart_v3(mb, mit, 300, 300, fs=16, numfs=12)}</div></div>')
    jbody += P_(("कुंडली के बारह खानों को यहाँ “हिस्से” कहा गया है। हर हिस्सा ज़िंदगी के कुछ विषय दिखाता है। ऊपर बीच वाला खाना पहला हिस्सा है, जो आप ख़ुद हैं।","The twelve boxes of the chart are called “parts” here. Each part shows some areas of life. The top middle box is the first part, which is you yourself."))
    jbody += table([T('ग्रह','Planet'), T('राशि','Sign'), T('कुंडली में जगह','Place in chart'), T('हालत','State')], rows, 'd')
    rec('fact:engine planet table + charts', 'birth details'); cs_('nature')
    janma = f'<div class="pg-jp">{glance}<div class="v4sec">{h2(T("जन्म की जानकारी और कुंडली","Birth details and charts"), id_="janma")}{jbody}</div></div>'
    # ---------------- 1 nature
    LL = V.lord(1); o = ''
    o += P_((f'आपका जन्म {SIGNS_HI[c.lagna]} राशि के उगते समय हुआ। आपकी कुंडली का मुख्य ग्रह {P2[LL]} है, जो कुंडली के {ORD_HI[V.hh(LL)-1]} हिस्से ({AREA[V.hh(LL)][0]}) में बैठा है।',
             f'You were born while {SIGN_EN[c.lagna]} was rising. The main planet of your chart is {PL_EN[LL]}, which sits in the {ORD_EN[V.hh(LL)-1]} part ({AREA[V.hh(LL)][1]}).'))
    lid = f'LORD-01-IN-{V.hh(LL):02d}'
    if lid in LTXT and KB[lid]['use'] != 'omit': o += P_(RU.say(lid, *LTXT[lid]), 'KB')
    nid = f'NAK-{nak+1:02d}'
    o += P_((f'जन्म के समय चंद्रमा {NAK_HI[nak]} नाम के तारे के पास था।', f'At birth the Moon was near the star {NAK_EN[nak]}.'))
    if nid in NTXT and KB[nid]['use'] != 'omit': o += P_(RU.say(nid, *NTXT[nid]), 'KB')
    RH = {r['key']: r for r in Xh['R']}; RE = {r['key']: r for r in Xe['R']}
    for key, ttl in tuple(x for x in (('prakriti', ('स्वभाव', 'Temperament')), ('sharir', ('शरीर और रूप', 'Body and bearing')), ('lagnaphal', ('उगती राशि का असर', 'Effect of the rising sign')),
                     ('rashiphal', ('चंद्र राशि का असर', 'Effect of the Moon sign')), ('nakshatra', ('जन्म-तारा', 'Birth star'))) if not (COMPACT and x[0] in ('sharir', 'nakshatra'))):
        if key in RH and key in RE:
            para = v3para(_first(RH[key].get('formal', []), 2), _first(RE[key].get('formal', []), 2), f'V3:R.{key}.formal')
            if para: o += para.replace('<p class="formal">', f'<p class="formal"><b>{T(*ttl)}:</b> ', 1)
            sj = v3p(RH[key].get('sujhav', ''), RE[key].get('sujhav', ''))
            if sj[0] and sj[1] not in SEEN: SEEN.add(sj[1]); o += sujhav_(sj, src=f'V3:R.{key}.sujhav')
    occ1 = [p for p in PL if V.hh(p) == 1]
    if occ1: o += P_((f'पहले हिस्से (आप ख़ुद) में {", ".join(P2[p] for p in occ1)} बैठे हैं। इनके बारे में आगे ग्रहों वाले भाग में पढ़ें।',
                      f'{", ".join(PL_EN[p] for p in occ1)} sit in the first part (yourself). Read about them in the planets section.'))
    rp = Xh['R'][0] if Xh['R'] else {}; rpe = Xe['R'][0] if Xe['R'] else {}
    sp = plain_pair(rp.get('saral', ''), rpe.get('saral', ''))
    if sp[0]: o += saral_(sp, src='V3:R.saral')
    if F.child: o += mat_(("यह बच्चे की कुंडली है। शादी, काम और पैसे की बातें आगे के जीवन के संकेत हैं; अभी पढ़ाई, सेहत और अच्छे संस्कार पर ध्यान दें।","This is a child’s chart. Marriage, work and money points are signs for later life; for now, focus on studies, health and good values."))
    S1 = sec('आपका स्वभाव', 'Your nature', o, True); cs_('helpful')
    # helpful planets
    o = P_(RU.say(fnc, f'आपकी उगती राशि वालों के लिए {", ".join(P2[p] for p in aus)} साथ देने वाले ग्रह हैं, और {", ".join(P2[p] for p in mal)} के समय और जगहों में थोड़ी सावधानी चाहिए',
                  f'for your rising sign {", ".join(PL_EN[p] for p in aus)} are the helpful planets, while the periods and places of {", ".join(PL_EN[p] for p in mal)} need some care'), 'KB')
    yk = [p for p in PL[:7] if F.fn.get(p) == 'yogakaraka']
    for p in yk:
        o += P_(RU.say('YOGA-YOGAKARAKA', f'{P2[p]} आपकी कुंडली के लिए ख़ास तौर पर शुभ है, क्योंकि यह कुंडली की मज़बूत जगह और भाग्य वाली जगह, दोनों का मालिक है; इसका समय तरक्की में साथ देता है',
                        f'{PL_EN[p]} is especially lucky for your chart, because it owns both a strong place and a fortune place; its period supports progress'), 'KB')
    pass   # V5: interpretive line removed (not backed by two works)
    S2 = sec('साथ देने वाले ग्रह', 'Helpful planets', o) if ok2(fnc) else ''; cs_('planets')
    # ---------------- 2 planets
    o = P_(('नीचे हर ग्रह के बारे में बताया गया है: वह कुंडली के किस हिस्से में है, किस हालत में है, और पुराने ग्रंथ उसके बारे में क्या कहते हैं।',
            'Below, each planet is described: which part of the chart it is in, its state, and what the old texts say about it.'))
    for p in PL:
        h = V.hh(p); d = F.P[p]['dig']; st_ = STATE.get(d, STATE['neutral'])
        extra_hi, extra_en = '', ''
        if p not in ('Rahu','Ketu') and F.P[p]['combust']: extra_hi += ' यह सूर्य के बहुत पास होने से थोड़ा दबा हुआ है।'; extra_en += ' It is somewhat subdued by being very close to the Sun.'
        if p not in ('Sun','Moon','Rahu','Ketu') and F.P[p]['retro']: extra_hi += ' जन्म के समय यह उल्टी चाल में दिख रहा था।'; extra_en += ' At birth it appeared to move backwards.'
        card = f'<div class="v4card"><h4>{T(P2[p], PL_EN[p])}</h4>'
        card += P_((f'{P2[p]} कुंडली के {ORD_HI[h-1]} हिस्से ({AREA[h][0]}) में, {SIGNS_HI[V.sg(p)]} राशि में है। यहाँ यह {st_[0]} है।{extra_hi}',
                    f'{PL_EN[p]} is in the {ORD_EN[h-1]} part ({AREA[h][1]}), in {SIGN_EN[V.sg(p)]}. Here it is {st_[1]}.{extra_en}'), 'fact:engine')
        pid = f'PLANET-{p.upper()}-IN-{h:02d}'
        if pid in PTXT and KB[pid]['use'] != 'omit': card += P_(RU.say(pid, *PTXT[pid]), 'KB')
        gi = [x for x in Xh['G'] if x[0] == p]; ge = [x for x in Xe['G'] if x[0] == p]
        if gi and ge:
            sents = lambda x: [y for y in re.split(r'(?<=[।.])\s+', x) if y.strip()]
            fh, fe_ = sents(gi[0][1]), sents(ge[0][1])
            if len(fh) == len(fe_) and not COMPACT: card += v3para(fh, fe_, f'V3:G.{p}.formal')
            fb = v3p(gi[0][2], ge[0][2])
            if fb[0] and fb[1] not in SEEN and not COMPACT: SEEN.add(fb[1]); card += P_(fb, f'V3:G.{p}.saral')
        o += card.replace('</p><p class="formal">', ' ') + '</div>'
    if True:
        o = o.replace('<div class="v4card">', '<div class="cardlist"><div class="v4card">', 1) + '</div>'
    o += mat_(("सेहत से जुड़ी कोई भी बात सिर्फ़ संकेत है। कोई तकलीफ़ हो तो डॉक्टर से ही मिलें।","Any health point here is only an indication. For any problem, see a doctor."))
    pv = plain_pair(Xh.get('graha_sujhav', ''), Xe.get('graha_sujhav', ''))
    if pv[0]: o += sujhav_(pv, src='V3:graha_sujhav')
    S3 = sec('ग्रह एक-एक करके', 'The planets one by one', o); cs_('parts')
    # ---------------- 3 the 12 parts
    o = P_(RU.say('KARAKA-PRINCIPLE', 'हर हिस्से को तीन बातों से साथ मिलाकर देखा जाना चाहिए: वह हिस्सा, उसका मालिक ग्रह, और उस विषय से जुड़ा ख़ास ग्रह',
                  'each part should be read from three things together: the part itself, the planet that owns it, and the planet linked with that subject'))
    for h in range(1, 13):
        lo = V.lord(h); lh = V.hh(lo)
        card = f'<div class="v4card"><h4>{T(f"{ORD_HI_N[h-1]} हिस्सा · {AREA[h][0]}", f"{ORD_EN[h-1]} part · {AREA[h][1]}")}</h4>'
        card += P_((f'इस हिस्से में {SIGNS_HI[(c.lagna+h-1)%12]} राशि है और इसका मालिक {P2[lo]} है, जो {ORD_HI[lh-1]} हिस्से ({AREA[lh][0]}) में बैठा है।',
                    f'This part holds {SIGN_EN[(c.lagna+h-1)%12]} and its owner is {PL_EN[lo]}, which sits in the {ORD_EN[lh-1]} part ({AREA[lh][1]}).'), 'fact:engine')
        lid = f'LORD-{h:02d}-IN-{lh:02d}'
        if lid in LTXT and KB[lid]['use'] != 'omit': card += P_(RU.say(lid, *LTXT[lid]), 'KB')
        sents = lambda x: [y for y in re.split(r'(?<=[।.])\s+', x) if y.strip()]
        bh, be = sents(Xh['B'][h-1][0])[1:], sents(Xe['B'][h-1][0])[1:]          # first V3 sentence repeats the sign/owner line above
        if len(bh) == len(be) and not COMPACT: card += v3para(bh, be, f'V3:B.{h}.formal')
        kid = f'BHAVA-KARAKA-{h:02d}'; ks = KB[kid]['cond']['karakas']
        def kst(p):
            sc = F.strong(p); return ('मज़बूत है','is strong') if sc >= 2 else ('ठीक-ठाक है','is fair') if sc >= 0 else ('थोड़ा कमज़ोर है','is a little weak')
        kh_ = '; '.join(f'{P2[p]} {kst(p)[0]}' for p in ks); ke_ = '; '.join(f'{PL_EN[p]} {kst(p)[1]}' for p in ks)
        sh_, se_ = RU.say(kid, f'इस हिस्से की बातें {", ".join(P2[p] for p in ks)} से भी देखी जाती हैं', f'this part is also read through {", ".join(PL_EN[p] for p in ks)}')
        card += P_((sh_ + f' आपकी कुंडली में {kh_}।', se_ + f' In your chart {ke_}.'), 'KB + V3:strong()')
        if h in HARD_H:
            hard_occ = [p for p in PL if V.hh(p) == h and p in ('Sun','Mars','Saturn','Rahu','Ketu')]
            if hard_occ:
                card += P_(RU.say('KARAKA-SATYACHARYA', f'कठिन हिस्सों में {", ".join(P2[p] for p in hard_occ)} जैसे सख़्त ग्रह उस हिस्से की मुश्किलों से लड़ने में मदद करते हैं',
                                  f'in the difficult parts, firm planets such as {", ".join(PL_EN[p] for p in hard_occ)} help fight that part’s troubles'), 'KB')
        lvl = F.level(h)
        if not STRICT2: card += P_({'good': ('कुल मिलाकर: यह हिस्सा आपकी कुंडली में मज़बूत है।', 'Overall: this part is strong in your chart.'),
                    'mixed': ('कुल मिलाकर: इस हिस्से में मिले-जुले संकेत हैं।', 'Overall: this part shows mixed signs.'),
                    'care': ('कुल मिलाकर: इस हिस्से के विषयों में धीरज और सावधानी से चलें।', 'Overall: move with patience and care in the matters of this part.')}[lvl], 'V3:level()')
        o += card.replace('</p><p class="formal">', ' ') + '</div>'
    o = o.replace('<div class="v4card">', '<div class="cardlist"><div class="v4card">', 1) + '</div>'
    bs = plain_pair(Xh.get('bhava_sujhav', ''), Xe.get('bhava_sujhav', ''))
    if bs[0]: o += sujhav_(bs, src='V3:bhava_sujhav')
    vs_c = [v3p(x, y) for x, y in zip(Xh['VS'][0], Xe['VS'][0])]; vs_g = [v3p(x, y) for x, y in zip(Xh['VS'][1], Xe['VS'][1])]
    vlist = lambda L_: '<ul class="v4 tight">' + ''.join(f'<li>{T(*x)}</li>' for x in L_ if x[0]) + '</ul>'
    if any(x[0] for x in vs_g): o += f'<h3 class="s">{T("सबसे मज़बूत हिस्से", "The strongest parts")}</h3>' + vlist(vs_g); rec('V3:VS strengths (house_score)', ' | '.join(x[1] for x in vs_g))
    if any(x[0] for x in vs_c): o += f'<h3 class="s">{T("ज़्यादा ध्यान माँगने वाले हिस्से", "Parts that need more care")}</h3>' + vlist(vs_c); rec('V3:VS cares (house_score)', ' | '.join(x[1] for x in vs_c))
    vsj = v3p(Xh.get('vs_sujhav', ''), Xe.get('vs_sujhav', ''))
    if vsj[0]: o += sujhav_(vsj, src='V3:vs_sujhav')
    S4 = sec('कुंडली के बारह हिस्से', 'The twelve parts of the chart', o, True); cs_('yogas')
    # ---------------- 4 yogas
    Y = V.yogas(); o = P_(('जब कुछ ग्रह ख़ास जगहों पर मिलते हैं, तो उसे “योग” यानी ग्रहों का शुभ मेल कहते हैं। आपकी कुंडली में ये योग मिले:', 'When some planets meet in special places, it is called a “yoga”, a lucky combination of planets. These were found in your chart:'))
    items = []; ylist_hi, ylist_en = [], []
    for yid, info in Y:
        if not ok2(yid): continue
        nm_hi, nm_en, how_hi, how_en, res_hi, res_en = YOGA[yid]
        if yid == 'YOGA-CHANDRA-SURYA':
            hi, en = RU.soft(yid, *CHSU[info]); items.append((f'<b>{nm_hi}:</b> {how_hi}। {hi}', f'<b>{nm_en}:</b> {how_en}. {en}')); continue
        if yid == 'YOGA-HARSHA-SARALA-VIMALA':
            RU.get(yid)
            for nm, vw in info:
                a_, b_, r_hi, r_en = HSV[nm]
                vh, ve = two_views(vw == 'both', 'जिसमें उस हिस्से का मालिक कठिन हिस्सों में हो' if vw == 'a' else 'जिसमें कठिन हिस्सों का कोई मालिक उस हिस्से में बैठा हो',
                                   'where that part’s owner is in a difficult part' if vw == 'a' else 'where an owner of a difficult part sits in that part')
                items.append((f'<b>{a_}:</b> {how_hi}। {vh} {"पुराने ग्रंथ कहते हैं" if vw == "both" else "ऐसा माना जाता है"} कि इससे {r_hi} मिलती है।',
                              f'<b>{b_}:</b> {how_en}. {ve} {"The old texts say" if vw == "both" else "It is believed"} that it gives {r_en}.'))
                ylist_hi.append(a_); ylist_en.append(b_)
            continue
        if yid == 'YOGA-NEECHABHANGA':
            RU.get(yid)
            for p, vw in info:
                vh, ve = two_views(vw == 'both', 'जिसमें एक ही शर्त काफ़ी है', 'where one condition is enough')
                items.append((f'<b>{nm_hi} ({P2[p]}):</b> {P2[p]} कमज़ोर हालत में है, पर उसे दूसरे ग्रहों से सहारा मिल रहा है। {vh} {"पुराने ग्रंथ कहते हैं" if vw == "both" else "ऐसा माना जाता है"} कि {res_hi}।',
                              f'<b>{nm_en} ({PL_EN[p]}):</b> {PL_EN[p]} is in a weak state but gets support from other planets. {ve} {"The old texts say" if vw == "both" else "It is believed"} that {res_en}.'))
            continue
        if yid == 'YOGA-KENDRA-TRIKONA-RAJA':
            RU.get(yid)
            prs_hi = ', '.join(f'{P2[x]} और {P2[y]}' for x, y, _ in info); prs_en = ', '.join(f'{PL_EN[x]} and {PL_EN[y]}' for x, y, _ in info)
            hi, en = RU.say(yid, res_hi, res_en)
            items.append((f'<b>{nm_hi}:</b> {how_hi} ({prs_hi})। {hi}', f'<b>{nm_en}:</b> {how_en} ({prs_en}). {en}')); ylist_hi.append(nm_hi); ylist_en.append(nm_en); continue
        if yid in ('YOGA-GAJAKESARI','YOGA-AMALA','YOGA-LAKSHMI','YOGA-KEMADRUMA'):
            RU.get(yid)
            one = {'YOGA-GAJAKESARI': {'a': ('जिसमें गुरु के साथ शुभ ग्रह का मेल भी ज़रूरी है','which also needs a gentle planet with Jupiter'), 'b': ('जिसमें सिर्फ़ चंद्रमा से गुरु की जगह देखी जाती है','which looks only at Jupiter’s place from the Moon')},
                   'YOGA-AMALA': {'a': ('जिसमें उस हिस्से में सिर्फ़ शुभ ग्रह होने चाहिए','which needs only gentle planets there'), 'b': ('जिसमें वहाँ कोई शुभ ग्रह होना काफ़ी है, इसलिए यह थोड़ा ही बनता है','where one gentle planet there is enough, so it forms only partly')},
                   'YOGA-LAKSHMI': {'a': ('जिसमें कुंडली के मुख्य ग्रह का मज़बूत होना भी ज़रूरी है','which also needs the chart’s main planet to be strong'), 'b': ('जिसमें शुक्र का भी अच्छी हालत में होना ज़रूरी है','which also needs Venus in a good state')},
                   'YOGA-KEMADRUMA': {'a': ('जो इसे थोड़े हल्के रूप में गिनती है','which counts it in a lighter form')}}[yid]
            vh, ve = two_views(info == 'both', *(one.get(info, ('', ''))))
            if yid == 'YOGA-KEMADRUMA':
                items.append((f'<b>{nm_hi}:</b> {how_hi}। {vh} ऐसा माना जाता है कि {res_hi}। इसे डर की बात न मानें; परिवार और दोस्तों से जुड़े रहें।',
                              f'<b>{nm_en}:</b> {how_en}. {ve} It is believed that {res_en}. Do not treat this as something to fear; stay connected with family and friends.'))
                continue
            items.append((f'<b>{nm_hi}:</b> {how_hi}। {vh} {"पुराने ग्रंथ कहते हैं" if info == "both" else "जिस राय से यह बनता है, उसके अनुसार"} {"कि " if info == "both" else ""}{res_hi}।',
                          f'<b>{nm_en}:</b> {how_en}. {ve} {"The old texts say that" if info == "both" else "By the view under which it forms,"} {res_en}.'))
            ylist_hi.append(nm_hi); ylist_en.append(nm_en); continue
        if yid == 'YOGA-ADHI':
            hi, en = RU.say(yid, res_hi, res_en)
            if info == 'partial': items.append((f'<b>{nm_hi} (थोड़ा):</b> चंद्रमा से छठे, सातवें या आठवें घर में से कुछ में शुभ ग्रह हैं, इसलिए यह योग थोड़ा ही बनता है। {hi}', f'<b>{nm_en} (partial):</b> gentle planets sit in some of the 6th, 7th and 8th places from the Moon, so this forms only partly. {en}'))
            else: items.append((f'<b>{nm_hi}:</b> {how_hi}। {hi}', f'<b>{nm_en}:</b> {how_en}. {en}'))
            ylist_hi.append(nm_hi); ylist_en.append(nm_en); continue
        hi, en = RU.say(yid, res_hi, res_en)
        items.append((f'<b>{nm_hi}:</b> {how_hi}। {hi}', f'<b>{nm_en}:</b> {how_en}. {en}'))
        if KB[yid]['use'] != 'soften': ylist_hi.append(nm_hi); ylist_en.append(nm_en)
    o += '<ul class="v4">' + ''.join(f'<li>{T(*x)}</li>' for x in items) + '</ul>'
    for x in items: rec('KB:yoga conditions (V4.yogas)', x[1])
    YP = {'YOGA-RUCHAKA': ['Mars'], 'YOGA-BHADRA': ['Mercury'], 'YOGA-HAMSA': ['Jupiter'], 'YOGA-MALAVYA': ['Venus'], 'YOGA-SASA': ['Saturn'], 'YOGA-GAJAKESARI': ['Jupiter', 'Moon'],
          'YOGA-AMALA': [], 'YOGA-LAKSHMI': [V.lord(9), 'Venus'], 'YOGA-ADHI': [], 'YOGA-SUNAPHA': ['Moon'], 'YOGA-ANAPHA': ['Moon'], 'YOGA-DURUDHARA': ['Moon']}
    yrows = []
    for yid, info in Y:
        pls = list(YP.get(yid, []))
        if yid == 'YOGA-KENDRA-TRIKONA-RAJA': pls = list(dict.fromkeys([x for a_, b_, _ in info for x in (a_, b_)]))
        if yid == 'YOGA-NEECHABHANGA': pls = [x for x, _ in info]
        if not pls or yid in ('YOGA-KEMADRUMA', 'YOGA-SAKATA', 'YOGA-CHANDRA-SURYA'): continue
        nh, ne = YOGA[yid][0], YOGA[yid][1]
        for q in pls:
            ks = [k for k in F.T if len(k) == 1 and k[0] == q and F.T[k][1] > now]
            if ks:
                k = min(ks, key=lambda k: F.T[k][0]); a0, a1 = F.T[k]
                yrows.append([T(nh, ne), T(P2[q], PL_EN[q]), f'{d_(max(a0, now))} – {d_(a1)}' + ('' if a0 > now else T(' (अभी)', ' (now)'))])
    if yrows:
        o += f'<h3 class="s">{T("इन मेलों से जुड़े ग्रहों के बड़े समय", "Main periods of the planets in these combinations")}</h3>' + table([T('मेल', 'Combination'), T('ग्रह', 'Planet'), T('अगला या चालू बड़ा समय', 'Next or current main period')], yrows, 'd')
        rec('fact:engine period dates; KB:yoga timing note', 'yoga planet period table')
    pass   # V5: interpretive line removed (not backed by two works)
    if ylist_hi: o += saral_((f'आपकी कुंडली में {len(ylist_hi)} शुभ मेल हैं: {", ".join(ylist_hi)}।', f'Your chart has {len(ylist_en)} lucky combinations: {", ".join(ylist_en)}.'))
    S5 = sec('आपकी कुंडली के शुभ मेल (योग)', 'Lucky combinations in your chart (yogas)', o); cs_('doshas')
    # ---------------- 5 manglik / kaal sarp / gandmool (calm wording; V3 facts)
    if STRICT2:
        o = manglik_v4(V, F, c, T, P_, caution_, RU)
    else:
        m = F.manglik(); o = ''
        on = m['lag'] or m['moon_']
        if on:
            canc = bool(m['canc'])
            o += P_(('मंगल कुंडली की उन जगहों में से एक में है जिन्हें लोग “मांगलिक” कहते हैं।' + (' आपकी कुंडली में ऐसी बातें भी हैं जो इसका असर बहुत हल्का कर देती हैं।' if canc else ''),
                     'Mars sits in one of the places that people call “Manglik”.' + (' Your chart also has factors that make its effect very light.' if canc else '')))
            o += v3para(Xh['DOSHA']['manglik'].get('formal', []), Xe['DOSHA']['manglik'].get('formal', []), 'V3:DOSHA.manglik.formal')
            o += caution_(('इससे डरने की ज़रूरत नहीं है। शादी तय करते समय दोनों की पूरी कुंडली साथ मिलाकर देखें। सिर्फ़ एक बात से ज़िंदगी का फ़ैसला न करें।', 'There is no need to fear this. When fixing a marriage, read both full charts together. Do not decide your life on one point alone.'))
        else:
            o += P_(('मंगल उन जगहों में नहीं है जिन्हें लोग “मांगलिक” कहते हैं। इस बारे में चिंता की ज़रूरत नहीं।', 'Mars is not in the places that people call “Manglik”. There is no need to worry about this.'))
    ks_ = F.kaalsarp()
    if STRICT2: pass     # Kaal Sarp: no source found in the works checked; not printed
    elif ks_['type']:
        o += P_(('सातों ग्रह राहु और केतु के एक ही ओर हैं; लोग इसे “कालसर्प” कहते हैं। यह जानकारी भर है, डरने की बात नहीं। कोई महँगी पूजा न कराएँ; सेवा, दान और अनुशासन ही अच्छे उपाय हैं।',
                 'All seven planets are on one side of Rahu and Ketu; people call this “Kaal Sarp”. This is information only, not a cause for fear. Do not pay for expensive rituals; service, charity and discipline are good remedies.'))
    else:
        o += P_(('ग्रह राहु और केतु के दोनों ओर बँटे हैं, इसलिए “कालसर्प” की बात आपकी कुंडली में नहीं बनती।', 'The planets are spread on both sides of Rahu and Ketu, so “Kaal Sarp” does not apply to your chart.'))
    if STRICT2: pass     # Gandmool: only one work found; not printed until a second is checked
    elif F.gandmool():
        o += P_((f'आपका जन्म-तारा {NAK_HI[nak]} उन छह तारों में है जिन्हें “गंडमूल” कहा जाता है। परिवार चाहे तो जन्म-तारे वाले दिन एक छोटी प्रार्थना कर सकता है; यह ज़रूरी नहीं है।',
                 f'Your birth star {NAK_EN[nak]} is one of the six stars called “Gandmool”. The family may say a short prayer on the birth-star day if they wish; it is not necessary.'))
    else:
        o += P_((f'आपका जन्म-तारा {NAK_HI[nak]} “गंडमूल” वाले तारों में नहीं है।', f'Your birth star {NAK_EN[nak]} is not one of the “Gandmool” stars.'))
    S6 = sec('मांगलिक विचार', 'Manglik check', o) if STRICT2 else sec('मांगलिक, कालसर्प और गंडमूल', 'Manglik, Kaal Sarp and Gandmool', o); cs_('sade')
    # ---------------- 6 Saturn's seven and a half years
    ss = F.saturn_status(); ms_ = a['rashi']; o = ''
    o += P_((f'जब शनि आपकी चंद्र राशि ({SIGNS_HI[ms_]}) से पिछली, उसी और अगली राशि में घूमता है, तो लगभग साढ़े सात साल के उस समय को “साढ़ेसाती” कहते हैं। चंद्र राशि से चौथी और आठवीं राशि में शनि के ढाई साल को “ढैया” कहते हैं।',
             f'When Saturn moves through the sign before, the same and the sign after your Moon sign ({SIGN_EN[ms_]}), that period of about seven and a half years is called “Sade Sati”. Saturn’s two and a half years in the 4th and 8th signs from the Moon sign are called “Dhaiya”.'))
    if ss['now']: o += verdict_((f'अभी साढ़ेसाती चल रही है: {d_(ss["now"][0])} से {d_(ss["now"][1])} तक।', f'Sade Sati is running now: from {d_(ss["now"][0])} to {d_(ss["now"][1])}.'), False)
    elif ss['kind'] and ss['kind'][0] in ('kantak','ashtam') and ss['cur']: o += verdict_((f'अभी ढैया चल रही है: {d_(ss["cur"][2])} तक।', f'Dhaiya is running now: until {d_(ss["cur"][2])}.'), False)
    else: o += verdict_(('अभी साढ़ेसाती या ढैया नहीं चल रही है।', 'Neither Sade Sati nor Dhaiya is running now.'))
    if ss['next']: o += P_((f'अगली साढ़ेसाती लगभग {d_(ss["next"][0])} से {d_(ss["next"][1])} तक रहेगी।', f'The next Sade Sati will run roughly from {d_(ss["next"][0])} to {d_(ss["next"][1])}.'))
    srows = []
    for rh, re_ in zip(Xh['SADE'].get('rows', []), Xe['SADE'].get('rows', [])):
        tx = v3p(rh[2], re_[2]); nm_ = v3p(rh[0], re_[0])
        if nm_[0]: srows.append([T(*nm_), re_[1], T(*tx) if tx[0] else ''])
    if srows: o += table([T('चरण', 'Phase'), T('कब से – कब तक', 'From – to'), T('क्या ध्यान रखें', 'What to keep in mind')], srows, 'd'); rec('V3:SADE.rows (engine ingress dates)', ' | '.join(r[0] for r in srows))
    sp = plain_pair(Xh['SADE'].get('saral', ''), Xe['SADE'].get('saral', ''))
    if sp[0]: o += saral_(sp)
    sp = plain_pair(Xh['SADE'].get('sujhav', ''), Xe['SADE'].get('sujhav', ''))
    if sp[0]: o += sujhav_(sp)
    S7 = sec('शनि की साढ़ेसाती और ढैया', 'Saturn’s Sade Sati and Dhaiya', o); cs_('fortune')
    bh_, be_ = Xh.get('bhagya') or {}, Xe.get('bhagya') or {}
    o = v3para(bh_.get('formal', []), be_.get('formal', []), 'V3:bhagya.formal')
    bp_ = v3p(bh_.get('saral', ''), be_.get('saral', ''))
    if bp_[0]: o += saral_(bp_, src='V3:bhagya.saral')
    bp_ = v3p(bh_.get('sujhav', ''), be_.get('sujhav', ''))
    if bp_[0]: o += sujhav_(bp_, src='V3:bhagya.sujhav')
    SB = sec('भाग्य और पिता', 'Fortune and father', o) if o else ''
    cs_('current')
    # ---------------- 7 current period
    o = P_(RU.say('VIM-ORDER', 'जन्म के समय पहला बड़ा समय उस ग्रह का होता है जिसके तारे के पास चंद्रमा हो, और फिर बाक़ी ग्रहों के बड़े समय एक तय क्रम में आते हैं',
                  'the first main period at birth belongs to the planet of the star near which the Moon sits, and the other main periods follow in a fixed order'))
    o += P_(RU.say('DASHA-GEN-SPEC', 'हर समय का फल उस ग्रह के स्वभाव और कुंडली में उसकी जगह, दोनों से देखा जाना चाहिए', 'each period should be read from both the planet’s nature and its place in the chart'))
    if md:
        k1 = F.cur_md; k2 = F.cur_ad
        o += P_((f'अभी आपका <b>{P2[md]} का बड़ा समय</b> चल रहा है: {d_(F.T[k1][0])} से {d_(F.T[k1][1])} तक। इसके अंदर अभी <b>{P2[ad]} का छोटा समय</b> चल रहा है: {d_(F.T[k2][0])} से {d_(F.T[k2][1])} तक।',
                 f'You are now in the <b>{PL_EN[md]} main period</b>: from {d_(F.T[k1][0])} to {d_(F.T[k1][1])}. Inside it, the <b>{PL_EN[ad]} sub-period</b> is running: from {d_(F.T[k2][0])} to {d_(F.T[k2][1])}.'))
        st_ = STATE.get(F.P[md]['dig'], STATE['neutral'])
        dh, de = RU.say('DASHA-DIGNITY-SCALE', 'ग्रह जितनी अच्छी हालत में हो, उसके समय के अच्छे फल उतने ही पूरे मिलते हैं', 'the better a planet’s state, the more fully its period gives good results')
        o += P_((dh + f' आपकी कुंडली में {P2[md]} {st_[0]} है।', de + f' In your chart {PL_EN[md]} is {st_[1]}.'))
        hi, en, tone = V.md_text(md)
        if hi: o += f'<h3 class="s">{T(f"{P2[md]} का बड़ा समय", f"The {PL_EN[md]} main period")}</h3>' + P_((hi, en))
        else:
            fb = plain_pair(Xh['DASHA'].get('saral', ''), Xe['DASHA'].get('saral', ''))
            o += f'<h3 class="s">{T(f"{P2[md]} का बड़ा समय", f"The {PL_EN[md]} main period")}</h3>' + (P_(fb) if fb[0] else P_(('यह समय मिले-जुले फल देने वाला है; मेहनत और योजना से चलें।', 'This period gives mixed results; move with effort and a plan.')))
        if md in mal: pass   # V5: "responsibility and running around" wording removed (beyond the sources)
        hi, en, tone = V.ad_text(md, ad)
        o += f'<h3 class="s">{T(f"{P2[ad]} का छोटा समय", f"The {PL_EN[ad]} sub-period")}</h3>'
        o += P_((hi, en)) if hi else P_(('यह छोटा समय बड़े समय के जैसा ही असर देता है।', 'This sub-period works much like the main period.'))
        if md == 'Jupiter' and ad == 'Ketu':
            o += sujhav_(RU.soft('REM-MRITYUNJAYA', 'इस छोटे समय में शरीर की तकलीफ़ में महामृत्युंजय मंत्र का जाप सहारा देता है; पर कोई भी तकलीफ़ हो तो डॉक्टर से ज़रूर मिलें',
                                     'in this sub-period, chanting the Mahamrityunjaya mantra gives support in physical trouble; but for any problem, do see a doctor'), src='KB')
        for ih, ie in zip(Xh['DASHA'].get('items', [])[:1 if COMPACT else 3], Xe['DASHA'].get('items', [])[:1 if COMPACT else 3]):
            sents = lambda x: [y for y in re.split(r'(?<=[।.])\s+', x) if y.strip()]
            fh, fe_ = sents(ih[1]), sents(ie[1])
            if len(fh) == len(fe_): o += v3para(fh, fe_, 'V3:DASHA.items')
        dsj = plain_pair(Xh['DASHA'].get('sujhav', ''), Xe['DASHA'].get('sujhav', ''))
        if dsj[0]: o += sujhav_(dsj)
    S8 = sec('अभी का समय', 'The current period', o, True); cs_('phases')
    # ---------------- 8 coming periods + life timeline
    o = ''
    if md:
        prow = []
        for rh, re_ in zip(Xh.get('PHASES', {}).get('rows', []), Xe.get('PHASES', {}).get('rows', [])):
            nm_ = v3p(rh[0], re_[0]); tx = v3p(rh[3], re_[3])
            if COMPACT and len(rh) > 4 and rh[4] == 'past': continue
            if nm_[0] and tx[0]: prow.append(f'<div class="v4card"><h4>{T(*nm_)} · {re_[1]} · {T(rh[2], re_[2])}</h4><p class="formal">{T(*tx)}</p></div>'); rec('V3:PHASES.rows (engine period dates)', tx[1])
        if prow: o += P_(('ज़िंदगी को बड़े समयों के हिसाब से चरणों में देखा जा सकता है। ये बातें केवल संभावित विषय हैं, तय घटनाएँ नहीं।', 'Life can be seen in phases by its main periods. These points are only likely themes, not fixed events.') if COMPACT else ('ज़िंदगी को बड़े समयों के हिसाब से चरणों में देखा जा सकता है। बीते चरणों की बातें केवल संभावित विषय हैं, तय घटनाएँ नहीं।', 'Life can be seen in phases by its main periods. Points for past phases are only likely themes, not fixed events.'), 'V3:PHASES') + '<div class="cardlist">' + ''.join(prow) + '</div>'
        mrows = []
        for k in sorted([k for k in F.T if len(k) == 1], key=lambda k: F.T[k][0]):
            a0, a1 = F.T[k]
            if a1 < c.local or (a0 - c.local).days > 365.25 * 100: continue
            stt = ('बीत गया', 'past') if a1 <= now else ('अभी', 'now') if a0 <= now else ('आगे', 'ahead')
            hi, en, tone = V.md_text(k[0])
            if STRICT2 and not hi: tone = 'mixed'
            word = {'good': ('साथ देने वाला','supportive'), 'care': ('धीरज वाला','asks for patience'), 'mixed': ('मिला-जुला','mixed')}[tone]
            if STRICT2 and not hi: word = ('—', '—')   # V5: no verified reading for this period -> no label
            mrows.append([T(f'{P2[k[0]]} का बड़ा समय', f'{PL_EN[k[0]]} main period'), f'{d_(max(a0, c.local))} – {d_(a1)}', T(*stt), f'<span class="tone-{tone}">{T(*word)}</span>'])
        RU.get('VIM-YEARS')
        o += f'<h3 class="s">{T("पूरे जीवन के बड़े समय", "Main periods across life")}</h3>' + table([T('बड़ा समय', 'Main period'), T('कब से कब तक', 'From – to'), T('स्थिति', 'Status'), T('स्वभाव', 'Tone')], mrows, 'd')
        ph = Xh.get('PHASES', {}).get('sujhav', ''); pe = Xe.get('PHASES', {}).get('sujhav', '')
        sp = plain_pair(ph, pe)
        if sp[0]: o += sujhav_(sp)
    S9 = sec('ज़िंदगी के चरण', 'Phases of life', o, True); cs_('topics')
    # ---------------- 9 life topics (V3 readings, plain lines only)
    o = ''; trows = []
    for th, te in zip(Xh['TOPIC'], Xe['TOPIC']):
        tt = plain_pair(th.get('title', ''), te.get('title', ''))
        if not tt[0]: continue
        body = '' if COMPACT else v3para(th.get('formal', []), te.get('formal', []), f'V3:TOPIC.{te.get("key")}.formal')
        sp = plain_pair(th.get('saral', ''), te.get('saral', ''))
        if sp[0] and not COMPACT: body += saral_(sp, src=f'V3:TOPIC.{te.get("key")}.saral')
        sj = plain_pair(th.get('sujhav', ''), te.get('sujhav', ''))
        if sj[0] and not COMPACT: body += sujhav_(sj, src=f'V3:TOPIC.{te.get("key")}.sujhav')
        cu = plain_pair(th.get('caution', '') or '', te.get('caution', '') or '')
        if cu[0] and not COMPACT: body += caution_(cu, src=f'V3:TOPIC.{te.get("key")}.caution')
        if COMPACT:   # one table row per area: reading + suggestion (the long cards are kept only in the full layout)
            fp = v3p(_first(th.get('formal', []), 1)[0] if th.get('formal') else '', _first(te.get('formal', []), 1)[0] if te.get('formal') else '')
            cell_h = (fp[0] + (f' <b>सुझाव:</b> {sj[0]}' if sj[0] else '') + (f' <i>{cu[0]}</i>' if cu[0] else '')).strip()
            cell_e = (fp[1] + (f' <b>Suggestion:</b> {sj[1]}' if sj[0] else '') + (f' <i>{cu[1]}</i>' if cu[0] else '')).strip()
            if cell_e and fp[0] and fp[1] not in SEEN:
                SEEN.add(fp[1]); trows.append([f'<b>{T(*tt)}</b>', T(cell_h, cell_e)])
                rec(f'V3:TOPIC.{te.get("key")}.formal+sujhav+caution', re.sub(r'<[^>]+>', '', cell_e))
            continue
        if body: o += f'<div class="v4card"><h4>{T(*tt)}</h4>{body}</div>'
    if COMPACT and trows: o += table([T('विषय', 'Area'), T('क्या दिखता है और क्या करें', 'What the chart shows and what to do')], trows, 'd topics')
    S10 = sec('ज़िंदगी के अलग-अलग विषय', 'Areas of life', o, True) if o else ''; cs_('match')
    # ---------------- 10 match (if partner)
    S11 = ''
    if inp.get('partner'):
        from . import couple as _couple
        q = norm_input(dict(inp['partner'], place_en=inp['partner'].get('place_en') or inp['place_en']))
        pc, ppj, ptr, pF = compute(q, now)
        X_ = dict(inp=inp, now=now, T=T, t=t, P_=P_, rec=rec, saral_=saral_, sujhav_=sujhav_, caution_=caution_, verdict_=verdict_, mat_=mat_,
                  table=table, RU=RU, KB=KB, LTXT=LTXT, PTXT=PTXT, NTXT=NTXT, d_=d_, c=c, F=F, V=V,
                  v3para=v3para, Xh=Xh, Xe=Xe,
                  partner=dict(name_hi=q['name_hi'], name_en=q['name_en'], gender=q['gender'], c=pc, F=pF, V=V4(pF),
                               Xh=_fix_caution(build_X(pF, 'hi', q['name_hi'], q['name_en'], q['gender']), 'hi'),
                               Xe=_fix_caution(build_X(pF, 'en', q['name_hi'], q['name_en'], q['gender']), 'en')))
        cs_('couple')
        S11 = f'<div class="couplewrap">' + sec(f'जोड़ी का मिलान: {inp["name_hi"].split()[0]} जी और {q["name_hi"].split()[0]} जी', f'Couple match: {inp["name_en"].split()[0]} and {q["name_en"].split()[0]}', _couple.build(X_), True) + '</div>'
    # ---------------- 11 remedies
    cs_('remedies')
    o = P_(RU.say('REM-PRINCIPLE', 'उपाय भक्ति और भलाई के काम हैं: प्रार्थना, मंत्र का जाप और दान', 'remedies are acts of devotion and kindness: prayer, chanting and charity'), 'KB')
    o += P_(RU.say('REM-WORSHIP-ADVERSE', 'उपाय उस ग्रह के लिए करना चाहिए जिसका समय या जगह अभी परख रही हो', 'a remedy should be aimed at the planet whose period or placement is testing you now'), 'KB')
    o += P_(RU.say('REM-OFFERINGS', 'ग्रह के रंग के फूल-कपड़े, दीया, धूप और अनाज अर्पित करके उन्हें दान कर देना अच्छा उपाय है', 'offering flowers and cloth of the planet’s colour, a lamp, incense and grain, and then giving them away in charity, is a good remedy'), 'KB')
    RU.get('REM-DANA-LIST')
    o += P_(('दान अपनी हैसियत के हिसाब से और काम आने वाली चीज़ों का करें, जैसे कपड़े, खाना या किसी की पढ़ाई में मदद।', 'Give in proportion to your means, and give useful things such as clothes, food or help with someone’s education.'))
    rows = []
    for ih, ie in zip(Xh['UPAY']['items'], Xe['UPAY']['items']):
        kh, ke = ih[0].split('·'), ie[0].split('·')
        kind = {'आचार': ('आचरण', 'Conduct'), 'दान': ('दान', 'Charity'), 'जप': ('जाप', 'Chanting')}.get(kh[0].strip(), (kh[0].strip(), ke[0].strip()))
        txt = plain_pair(ih[1], ie[1])
        if txt[0]: rows.append([T(*kind), T(kh[1].strip(), ke[1].strip()), T(*txt)])
    up = v3p(Xh['UPAY'].get('formal', ''), Xe['UPAY'].get('formal', ''))
    if up[0]: o += P_(up, 'V3:UPAY.formal')
    if rows: o += table([T('तरीका', 'Way'), T('ग्रह', 'Planet'), T('क्या करें', 'What to do')], rows, 'd'); rec('V3:UPAY.items', 'remedy table')
    o += sujhav_(('एक साथ सब उपाय न करें; जो उपाय आप नियम से निभा सकें, वही चुनें।', 'Do not try every remedy at once; choose one you can keep up regularly.'))
    if STRICT2: o += caution_(('रत्न ज़रूरी नहीं है। कोई रत्न पहनना हो, तो पहले किसी योग्य ज्योतिषी को पूरी कुंडली दिखाएँ।', 'A gemstone is not essential. If you wish to wear one, first show the full chart to a qualified astrologer.'))
    o += caution_(('कोई भी महँगी पूजा या डर दिखाने वाले उपाय की ज़रूरत नहीं है।', 'There is no need for any expensive ritual or fear-based remedy.'))
    S12 = sec('आसान उपाय', 'Simple remedies', o, True); cs_('gems')
    # ---------------- 12 gems (V3 choice, plain)
    G_h, G_e = Xh['GEMS'], Xe['GEMS']; o = ''
    vp = plain_pair(G_h.get('verdict', ''), G_e.get('verdict', ''))
    if vp[0]: o += P_(vp, 'V3:GEMS.verdict')
    gf = v3p(G_h.get('formal', ''), G_e.get('formal', ''))
    if gf[0]: o += P_(gf, 'V3:GEMS.formal')
    grows = []
    for gh, ge_ in zip(G_h.get('sub', []), G_e.get('sub', [])):
        x = v3p(gh[1], ge_[1])
        if x[0]: grows.append([T(gh[0], ge_[0]), T(*x)])
    if grows: o += table([T('रत्न', 'Gemstone'), T('किस ग्रह के लिए', 'For which planet')], grows, 'd'); rec('V3:GEMS.sub (chart-first choice)', ' | '.join(r[0] for r in grows))
    o += caution_(('रत्न ज़रूरी नहीं है। कोई रत्न पहनना हो, तो पहले किसी योग्य ज्योतिषी को पूरी कुंडली दिखाएँ। रत्न किसी दवा, मेहनत या समझदारी की जगह नहीं ले सकता।', 'A gemstone is not essential. If you wish to wear one, first show the full chart to a qualified astrologer. A gemstone cannot replace medicine, effort or good sense.'))
    sp = plain_pair(G_h.get('sujhav', ''), G_e.get('sujhav', ''))
    if sp[0]: o += sujhav_(sp)
    S13 = sec('रत्न के बारे में', 'About gemstones', o)
    if STRICT2: S13 = ''; o_g = ''   # gem choice is V3 logic; the 'no gem needed' line is kept in remedies
    # ---------------- 13 current and next five years (dasha windows + slow-planet weather)
    cs_('five')
    from ..interp.lib_b import TR as TRV3
    GTRIM = {('Jupiter', 1): ('स्वास्थ्य के लिए संयम रखें', 'keep moderation for health'),
             ('Saturn', 10): ('पुराने ग्रंथ इसे काम-काज के लिए परखने वाला समय मानते हैं; धीरज और मेहनत से चलें', 'the old texts count this as a testing time for work; move with patience and effort')}
    def gtxt(nm, h, txt):
        """Transit-from-Moon text: printed only when two works support it (some lines trimmed or corrected to what the sources say)."""
        if not STRICT2: return v3p(txt[0], txt[1])
        if (nm, h) == ('Saturn', 10): RU.get('GOCHARA-SATURN-10-CARE') if 'GOCHARA-SATURN-10-CARE' in KB else None; return GTRIM[(nm, h)]
        gid = f'GOCHARA-{nm.upper()}-{h:02d}'
        if not ok2(gid): return ('', '')
        RU.get(gid) if gid in KB else RU.used.append(gid)
        if (nm, h) in GTRIM: return GTRIM[(nm, h)]
        return _plain_pair(PV.hi(txt[0]), PV.en(txt[1]))
    end5 = now + dt.timedelta(days=int(365.25 * 5))
    HEADS = [('money', ('पैसा, आमदनी', 'Money, income'), ('पैसा', 'Money'), (2, 11)),
             ('save', ('ख़र्च, बचत', 'Expenses, savings'), ('ख़र्च', 'Spending'), (12, 2)),
             ('work', ('काम, नौकरी, व्यापार', 'Work, job, business'), ('काम', 'Work'), (10, 11)),
             ('health', ('सेहत की प्रवृत्ति', 'Health tendencies'), ('सेहत', 'Health'), (1, 6, 8)),
             ('rel', ('रिश्ते, शादी', 'Relationships, marriage'), ('रिश्ते', 'Ties'), (7,)),
             ('fam', ('परिवार, बच्चे', 'Family, children'), ('परिवार', 'Family'), (2, 4, 5)),
             ('edu', ('पढ़ाई, सीखना', 'Education, learning'), ('पढ़ाई', 'Study'), (4, 5, 9)),
             ('home', ('यात्रा, घर, संपत्ति', 'Travel, home, property'), ('घर', 'Home'), (3, 4, 9, 12))]
    def kar(hs):
        out = []
        for h in hs:
            kid = f'BHAVA-KARAKA-{h:02d}'
            if KB[kid]['use'] != 'omit': out += [p for p in KB[kid]['cond']['karakas'] if p not in out]
        return out
    def link(p, hs):
        """V3 activation rule: the period planet sits in, owns, or naturally indicates one of the area's parts."""
        why = []
        if V.hh(p) in hs: why.append('sits')
        if any(h in hs for h in F.owns(p)): why.append('owns')
        if p in kar(hs): why.append('indicator')
        return why
    TXT = {
     'money': {'good': ('आमदनी बढ़ने की ओर झुकाव है; नए स्रोत बन सकते हैं।', 'income tends to grow; new sources can open up.'),
               'steady': ('आमदनी के विषय सक्रिय रहते हैं; मेहनत के हिसाब से फल।', 'income matters stay active; results follow effort.'),
               'care': ('आमदनी में उतार-चढ़ाव हो सकता है; जल्दबाज़ी के सौदों से बचें।', 'income can go up and down; avoid hasty deals.')},
     'save': {'good': ('बचत जमा करने के लिए अच्छा समय।', 'a good time to build savings.'),
              'steady': ('ख़र्च और बचत का हिसाब नियमित रखें।', 'keep a regular watch on spending and savings.'),
              'care': ('ख़र्च बढ़ने की ओर झुकाव है; ख़र्च पर लगाम रखें।', 'spending tends to rise; keep it in check.')},
     'work': {'good': ('काम और पहचान में आगे बढ़ने का साथ मिलता है।', 'work and recognition tend to move forward.'),
              'steady': ('काम के विषय सक्रिय रहते हैं; ज़िम्मेदारी बढ़ सकती है।', 'work matters stay active; responsibility can increase.'),
              'care': ('काम में दबाव या बदलाव हो सकता है; धीरज से योजना बनाकर चलें।', 'work can bring pressure or change; move patiently with a plan.')},
     'health': {'good': ('ऊर्जा ठीक रहने की ओर झुकाव है; अच्छी दिनचर्या बनाए रखें।', 'energy tends to stay steady; keep a good routine.'),
                'steady': ('सेहत के विषय ध्यान माँगते हैं; नींद, खान-पान और व्यायाम नियमित रखें।', 'health matters ask for attention; keep sleep, food and exercise regular.'),
                'care': ('सेहत पर ज़्यादा ध्यान दें; नियमित जाँच कराएँ और कोई तकलीफ़ हो तो डॉक्टर से मिलें।', 'give health more attention; keep regular check-ups and see a doctor for any problem.')},
     'rel': {'good': ('रिश्तों और साझेदारी में मेल-जोल बढ़ने की ओर झुकाव है।', 'relationships and partnerships tend to grow warmer.'),
             'steady': ('रिश्तों के विषय सक्रिय रहते हैं; खुलकर बात करें।', 'relationship matters stay active; talk openly.'),
             'care': ('रिश्तों में धीरज रखें; छोटी बातों को बड़ा न होने दें।', 'keep patience in relationships; do not let small issues grow.')},
     'fam': {'good': ('परिवार से साथ और ख़ुशी मिलने की ओर झुकाव है।', 'family tends to bring support and joy.'),
             'steady': ('परिवार के विषय सक्रिय रहते हैं; बड़ों और बच्चों को समय दें।', 'family matters stay active; give time to elders and children.'),
             'care': ('परिवार की ज़िम्मेदारियाँ बढ़ सकती हैं; शांति से बात करें।', 'family responsibilities can increase; talk calmly.')},
     'edu': {'good': ('पढ़ाई और नई चीज़ें सीखने के लिए अच्छा साथ।', 'good support for study and learning new things.'),
             'steady': ('सीखने के विषय सक्रिय रहते हैं; नियमित अभ्यास रखें।', 'learning matters stay active; keep regular practice.'),
             'care': ('पढ़ाई में ध्यान भटक सकता है; छोटे लक्ष्य बनाकर चलें।', 'focus in studies can waver; work with small goals.')},
     'home': {'good': ('घर, संपत्ति या यात्रा के कामों में साथ मिलता है।', 'home, property or travel plans tend to get support.'),
              'steady': ('घर और यात्रा के विषय सक्रिय रहते हैं; काग़ज़ात ठीक से देखें।', 'home and travel matters stay active; check papers carefully.'),
              'care': ('घर या यात्रा के कामों में देरी हो सकती है; बड़े सौदे सोच-समझकर करें।', 'home or travel plans can see delays; think big deals through.')}}
    SYM = {'good': '▲', 'steady': '●', 'care': '◆', 'none': '–'}
    def head_tone(key, hs, md_, ad_, base):
        """V3 sub-period rule, generalised to the eight heads: the sub-period planet activates an area when it sits in,
        owns, or naturally indicates one of the area's parts. A helpful (not care-listed) planet in a supportive
        sub-period gives a supportive direction; a care-listed planet or a care sub-period gives an active, mixed or care direction."""
        p = ad_; why = link(p, hs)
        if not why: return 'none', None, None, []
        if key == 'save' and (V.hh(p) == 12 or 12 in F.owns(p)): return 'care', p, 'sub', why
        if key == 'health' and (V.hh(p) in (6, 8) or any(h in (6, 8) for h in F.owns(p))):
            return ('care' if base == 'care' else 'steady'), p, 'sub', why
        if base == 'care': return 'care', p, 'sub', why
        if p in mal: return 'steady', p, 'sub', why
        return ('good' if base == 'good' else 'steady'), p, 'sub', why
    wins = sorted([k for k in F.ads_between(now, end5)], key=lambda k: F.T[k][0])
    o = P_(('इस भाग में आज से अगले पाँच साल को आपके छोटे समयों (बड़े समय के अंदर के हिस्सों) में बाँटा गया है, उनकी तारीख़ों के साथ। केवल वही बातें लिखी गई हैं जिन पर दो अलग-अलग भरोसेमंद स्रोत सहमत हैं। यह दिशा का इशारा है, पक्की भविष्यवाणी नहीं; इसमें कोई रक़म या गारंटी नहीं दी जाती।',
            'This part splits the next five years from today into your sub-periods (the parts inside a main period), with their dates. Only points that two separate trusted sources agree on are written. This shows a direction, not a fixed prediction; no amounts or guarantees are given.'), 'framing') if STRICT2 else \
        P_(('इस भाग में आज से अगले पाँच साल को आपके छोटे समयों (बड़े समय के अंदर के हिस्सों) में बाँटा गया है। हर समय के लिए बताया गया है कि ज़िंदगी के किन विषयों पर उसका असर ज़्यादा दिखता है। यह दिशा का इशारा है, पक्की भविष्यवाणी नहीं; इसमें कोई रक़म या गारंटी नहीं दी जाती।',
            'This part splits the next five years from today into your sub-periods (the parts inside a main period). For each one it shows which areas of life it touches most. This shows a direction, not a fixed prediction; no amounts or guarantees are given.'), 'framing')
    if not STRICT2: o += P_(('किसी विषय पर असर तब गिना गया है जब उस समय का ग्रह उस विषय के हिस्से में बैठा हो, उसका मालिक हो, या उस विषय का स्वाभाविक सूचक हो। जिस विषय पर कोई ख़ास असर नहीं बनता, वहाँ कुछ नया नहीं लिखा गया।',
             'An area counts as touched when the period’s planet sits in that area’s part, owns it, or is its natural indicator. Where no clear link forms, nothing extra is written.'), 'V3:activation-rule + KB:BHAVA-KARAKA-*')
    rows = []; blocks = ''
    for k in wins:
        md_, ad_ = k; a0, a1 = F.T[k]; s0 = max(a0, now)
        hi_, en_, base = V.ad_text(md_, ad_)
        tones = {key: head_tone(key, hs, md_, ad_, base) for key, _, _, hs in HEADS}
        rows.append([T(f'{P2[md_]}–{P2[ad_]}', f'{PL_EN[md_]}–{PL_EN[ad_]}'), f'<span class="dt">{d_(s0)} –<br>{d_(a1)}</span>',
                     (f'<span class="tone-{ {"good":"good","care":"care"}.get(base,"mixed") }">{T(*{"good":("साथ","support"),"care":("सावधानी","care"),"mixed":("मिला-जुला","mixed")}[base])}</span>' if (hi_ or not STRICT2) else '—')]
                    + ([] if STRICT2 else [SYM[tones[key][0]] for key, _, _, _ in HEADS]))
        b = f'<div class="v4card five"><h4>{T(f"{P2[md_]} का बड़ा समय – {P2[ad_]} का छोटा समय", f"{PL_EN[md_]} main – {PL_EN[ad_]} sub-period")} · {d_(s0)} – {d_(a1)}</h4>'
        if hi_: b += P_((hi_, en_), 'KB')
        elif not STRICT2: b += P_(('यह छोटा समय बड़े समय के जैसा ही असर देता है।', 'This sub-period works much like the main period.'), 'framing:same-as-main')
        lines = []; none_hi, none_en = [], []
        for key, nm, short, hs in ([] if STRICT2 else HEADS):   # V5: activation rule not verified by two works
            tn, p, role, why = tones[key]
            if tn == 'none': none_hi.append(nm[0]); none_en.append(nm[1].lower()); continue
            wh = {'sits': ('बैठा है', 'sits there'), 'owns': ('मालिक है', 'owns it'), 'indicator': ('सूचक है', 'is its indicator')}[why[0]]
            lines.append((f'<b>{nm[0]}:</b> {TXT[key][tn][0]} <span class="why">({P2[p]} इस विषय के हिस्से का {wh[0]})</span>' if why[0] != 'sits' else f'<b>{nm[0]}:</b> {TXT[key][tn][0]} <span class="why">({P2[p]} इस विषय के हिस्से में बैठा है)</span>',
                          f'<b>{nm[1]}:</b> {TXT[key][tn][1][:1].upper()}{TXT[key][tn][1][1:]} <span class="why">({PL_EN[p]} {wh[1]})</span>'))
            rec(f'V3:activation-rule head={key} planet={p} role={role} link={"+".join(why)} tone={tn} base={base}; KB:FUNC-{SIGN_EN[c.lagna].upper()}' + (f',BHAVA-KARAKA' if 'indicator' in why else ''), lines[-1][1])
        if lines: b += '<ul class="v4 tight heads">' + ''.join(f'<li>{T(*x)}</li>' for x in lines) + '</ul>'
        if none_hi and not COMPACT: b += P_((f'इन विषयों पर इस समय कोई ख़ास इशारा नहीं: {", ".join(none_hi)}; नियमित मेहनत जारी रखें।', f'No special signal in this period for: {", ".join(none_en)}; keep up steady effort.'), 'V3:activation-rule (no link)')
        # slow-planet weather (sidereal sign changes from the engine; results by place from the Moon: V3 table)
        wl_hi, wl_en = [], []
        for nm in ('Jupiter', 'Saturn', 'Rahu'):
            sg_ = F.sign_at(nm, s0)
            txt = TRV3[nm][(sg_ - F.ms) % 12] if nm in TRV3 else None
            if not txt: continue
            pp = gtxt(nm, (sg_ - F.ms) % 12 + 1, txt)
            if pp[0]: wl_hi.append(f'{P2[nm]} {SIGNS_HI[sg_]} में (चंद्र राशि से {ORD_HI[(sg_ - F.ms) % 12]} स्थान): {pp[0]}'); wl_en.append(f'{PL_EN[nm]} in {SIGN_EN[sg_]} ({ORD_EN[(sg_ - F.ms) % 12]} from the Moon sign): {pp[1]}')
        told = {(nm, F.sign_at(nm, s0)) for nm in ('Jupiter', 'Saturn', 'Rahu')}
        for nm, t_, f0, f1 in F.ingress_list(s0, min(a1, end5), names=('Saturn', 'Jupiter', 'Rahu')):
            if nm == 'Ketu': continue
            txt = TRV3.get(nm, [None]*12)[(f1 - F.ms) % 12] if (nm, f1) not in told else None; told.add((nm, f1))
            pp = gtxt(nm, (f1 - F.ms) % 12 + 1, txt) if txt else ('', '')
            if COMPACT and pp[0]:   # first sentence only
                h1 = re.split(r'(?<=[।])\s+', pp[0])[0]; e1 = re.split(r'(?<=[.])\s+', pp[1])[0]
                pp = (h1, e1) if h1.endswith('।') == e1.endswith('.') else pp
                pp = (pp[0].rstrip('।'), pp[1].rstrip('.'))
            if not pp[0] and txt is None:
                wl_hi.append(f'{d_(t_)} से {P2[nm]} फिर {SIGNS_HI[f1]} में'); wl_en.append(f'from {d_(t_)} {PL_EN[nm]} back in {SIGN_EN[f1]}')
                if nm == 'Rahu': wl_hi.append(f'उसी दिन से केतु {SIGNS_HI[(f1 + 6) % 12]} में'); wl_en.append(f'from the same day Ketu in {SIGN_EN[(f1 + 6) % 12]}')
                continue
            wl_hi.append(f'{d_(t_)} से {P2[nm]} {SIGNS_HI[f1]} में' + (f': {pp[0]}' if pp[0] else '')); wl_en.append(f'from {d_(t_)} {PL_EN[nm]} in {SIGN_EN[f1]}' + (f': {pp[1]}' if pp[1] else ''))
            if nm == 'Rahu': wl_hi.append(f'उसी दिन से केतु {SIGNS_HI[(f1 + 6) % 12]} में'); wl_en.append(f'from the same day Ketu in {SIGN_EN[(f1 + 6) % 12]}')
        if wl_hi:
            b += f'<p class="formal wx"><b>{T("मौसम जैसा असर (धीमे ग्रहों की चाल):", "Weather (slow planets’ movement):")}</b> ' + T('; '.join(wl_hi) + '।', '; '.join(wl_en) + '.') + '</p>'
            rec('ENGINE:sidereal ingresses + V3:TR-from-Moon table', '; '.join(wl_en))
        tip = {'good': ('नए काम शुरू करने और आगे बढ़ने के लिए अच्छा समय।', 'A good time to start new work and expand.'), 'mixed': ('योजना बनाकर चलें; हाथ के काम पूरे करें।', 'Go with a plan; finish what is in hand.'),
               'care': ('संयम, बचत और सेहत को पहले रखें।', 'Put restraint, savings and health first.')}[base]
        if not STRICT2: b += sujhav(T(*tip)); rec('V3:yearly-tip by tone', tip[1])
        blocks += b + '</div>'
    head = [T('समय', 'Period'), T('कब से – कब तक', 'From – to'), T('कुल', 'Overall')] + ([] if STRICT2 else [T(*sh) for _, _, sh, _ in HEADS])
    o += table(head, rows, 'd five')
    if not STRICT2: o += f'<p class="legend5">{T("▲ साथ देने वाला  ● सक्रिय, मिला-जुला  ◆ सावधानी  – कोई ख़ास इशारा नहीं", "▲ supportive  ● active, mixed  ◆ needs care  – no special signal")}</p>'
    rec('table: rows mirror the per-window lines below', 'summary table')
    o += blocks
    o += caution_(('यह भाग केवल दिशा बताता है। कोई रक़म, नौकरी, शादी, संतान या सेहत की गारंटी नहीं दी जाती। ज़रूरी फ़ैसलों में अपनी समझ, परिवार और जानकारों की सलाह लें।', 'This part only shows direction. No amount, job, marriage, child or health outcome is guaranteed. For important decisions, use your judgement and take advice from family and experts.'))
    S15 = sec('आने वाले 5 साल', 'Current and next 5 years', o, True)
    cs_('conclusion')
    # ---------------- 13 conclusion + disclaimers
    o = ''
    for x, y in zip(Xh['CONC'], Xe['CONC']):
        cp = plain_pair(x, y)
        if cp[0]: o += P_(cp, 'V3:CONC')
    # V5: closing "the yogas support you" line removed (interpretive, not backed by two works)
    if not any('not a final verdict on fate' in x for x in Xe['CONC']):
        o += P_(('यह पत्रिका मार्गदर्शन है, भाग्य का आख़िरी फ़ैसला नहीं। मेहनत, अच्छा आचरण और बड़ों का आशीर्वाद सबसे बड़े उपाय हैं। शुभमस्तु।', 'This report is guidance, not a final verdict on fate. Effort, good conduct and the blessings of elders are the greatest remedies. May all be well.'))
    # both languages in every version, kept out of the translator so each appears exactly once
    o += f'<div class="disc"><span class="gen" lang="hi">{DISC_HI}</span><br><span class="gen" lang="en">{DISC_EN}</span></div><p class="kv3note"><span class="gen" lang="hi">{CONSULT[0]}</span><br><span class="gen" lang="en">{CONSULT[1]}</span></p>'
    S14 = sec('निष्कर्ष', 'Conclusion', o, True)
    phal = f'<div class="pg-phal">{khand(T("आपकी कुंडली · आसान भाषा में", "Your chart · in simple language"), T("V5 · साफ़ भाषा, दो स्रोतों से जाँची जानकारी, आने वाले 5 साल", "V5 · clearer, checked against two sources, with a 5-year outlook"))}' + S1 + S2 + S3 + S4 + S5 + S6 + S7 + SB + S8 + S9 + S10 + S11 + S12 + S13 + S15 + S14 + '</div>'
    body = cover + janma + phal
    hdr = R.P['hdr']
    title = {'hi': f'{hdr} · जन्म पत्रिका (V5)', 'en': f'{hdr} · Birth chart (V5)', 'bi': f'{hdr} · जन्म पत्रिका · Birth chart (V5)'}[L]
    cs = css(hdr).replace('PRIVATE · V3', 'PRIVATE · V5')
    html = (f'<!doctype html><html lang="{"en" if L == "en" else "hi"}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{title}</title><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            '<link href="https://fonts.googleapis.com/css2?family=Martel:wght@400;600;700;800&family=Mukta:wght@400;500;600;700&family=Noto+Serif+Devanagari:wght@400;600;700&display=swap" rel="stylesheet">'
            f'<style>{i18n.page_css(cs, L)}{i18n.EXTRA_CSS}{V4_CSS}</style></head><body>{body}</body></html>')
    html = i18n.translate(html, L)
    html = re.sub(r'>Asc<', '>Rise<', html)       # chart marker: plain word, not the jargon abbreviation
    R.used = RU.used; R.trace = TRACE
    return html, R


