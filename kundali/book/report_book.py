"""Book-style report: the Hindi-first, then-English "numbered chapters" format, built for ANY birth details.

What is generic here: the cover, the Hindi/English contents list, the chapter order, the heading bars, the suggestion
boxes, the life-phase and date sections, and the technical part of book-plus. Every number (positions, panchang, dasha dates,
transits, strengths) comes from the app's own calculation engine (Lahiri ayanamsa) for the birth details entered in the
form. Every sentence of reading comes from the app's rule-based text (the same text bank the classic report uses); no
hand-written text about any particular person is part of this module.
book   : the 20 life-area chapters, then phases, next 2 years, next 5 years, struggles and chances, remedies, conclusion.
book-plus : book plus birth star, yogas, doshas, gemstones (information only), focus areas, and a technical part (tables, charts)."""
import re, datetime as dt, html as _h
from ..report import (Lg, compute, norm_input, make_P, k3args, WebReport, zipx, _fix_caution, guna_sec, PILL)
from ..interp.gen import build_X
from ..render_pdf import *
from ..heads import *
from ..engine import LORD, PL_HI
from ..lex import PL_EN, SIGN_EN
from ..translit import name_hi as _name_hi
from ..report import make_chart
from .. import i18n

BRAND_EN = 'KUNDALI.LIFEBOOK · VEDIC REPORT'
BRAND_HI = 'kundali.lifebook · ज्योतिषी'

# (key, Hindi title, English title, source section keys in the rule-based text) in reading order
LIFE = [
 ('nature',  'स्वभाव और व्यक्तित्व', 'Nature and Personality', ('prakriti',)),
 ('look',    'रूप-रंग और हाव-भाव', 'Appearance and Body Language', ('sharir',)),
 ('strength','ताक़त और कमज़ोरियाँ', 'Strengths and Weaknesses', None),
 ('mind',    'मन, गुस्सा और तनाव', 'Mind, Anger and Stress', ('man',)),
 ('habits',  'आदतें और दिनचर्या', 'Habits and Daily Routine', ('dincharya',)),
 ('edu',     'पढ़ाई और ज्ञान', 'Education and Knowledge', ('shiksha',)),
 ('career',  'करियर: नौकरी या व्यापार', 'Career: Job or Business', ('karya',)),
 ('partner', 'व्यापार में साझेदारी', 'Business Partnerships', ('sajhedari',)),
 ('share',   'शेयर बाज़ार में किस्मत', 'Share-Market Luck', ('share',)),
 ('money',   'धन: कमाई, बचत, ख़र्च, कर्ज़', 'Money: Earning, Saving, Spending, Debt', ('dhan',)),
 ('home',    'मकान, वाहन और ज़मीन', 'Property, Vehicle and Land', ('bhumi',)),
 ('family',  'पिता, माता और भाई-बहन', 'Father, Mother and Siblings', ('parivar',)),
 ('marriage','विवाह और जीवनसाथी', 'Marriage and Spouse', ('vivah',)),
 ('guna',    'गुण मिलान', 'Guna Milan', 'guna'),
 ('kids',    'संतान', 'Children', ('santan',)),
 ('friends', 'दोस्त और समाज में छवि', 'Friends and Social Image', ('mitra',)),
 ('enemy',   'शत्रु, कोर्ट-कचहरी और प्रतिस्पर्धा', 'Enemies, Court and Competition', ('shatru',)),
 ('travel',  'यात्रा और विदेश', 'Travel and Foreign Links', ('yatra',)),
 ('dharma',  'धर्म और आध्यात्म', 'Religion and Spirituality', ('dharma',)),
 ('lucky',   'शुभ अंक, रंग, दिन और दिशा', 'Lucky Numbers, Colours, Days and Direction', None),
 ('health',  'स्वास्थ्य: विस्तार से', 'Health in Detail', ('swasthya',)),
]
EXTRA21 = [
 ('star',    'जन्म नक्षत्र, लग्न और चंद्र राशि', 'Birth Star, Ascendant and Moon Sign', ('nakshatra', 'lagnaphal', 'rashiphal', 'mahatva')),
 ('yogas',   'कुंडली के शुभ योग', 'Good Yogas in the Chart', ('yoga', 'anya')),
 ('doshas',  'दोष विचार: मांगलिक, नाड़ी, कालसर्प, साढ़ेसाती (बिना डर के)', 'Doshas: Manglik, Kaal Sarp, Gandmool, Sade Sati (Without Fear)', ('dosha', 'manglik', 'kaalsarp', 'gandmool', 'sadesati')),
 ('gems',    'रत्न: सिर्फ़ जानकारी (पूरी जाँच के बिना कोई रत्न नहीं)', 'Gemstones: Information Only (No Gem Without a Full Check)', ('ratna',)),
]
TIME = [
 ('phases',  'जीवन के महत्वपूर्ण चरण: भूत, वर्तमान, भविष्य', 'Important Phases of Life: Past, Present, Future', ('phases',)),
 ('dates',   'अगले 2 साल: महत्वपूर्ण तारीख़ें', 'Next 2 Years: Important Dates', ('gochar',)),
 ('five',    'अगले 5 साल और आगे: दशा के हिसाब से', 'Next 5 Years and Beyond: By Dasha', ('dashaphal', 'varshik')),
]
FOCUS21 = [('focus', 'आने वाले वर्षों के मुख्य ध्यान-क्षेत्र', 'Focus Areas for the Coming Years', ('bhagyoday', 'focus', 'shubhsamay'))]
END = [
 ('vs',      'संघर्ष बनाम अवसर', 'Struggles vs Opportunities', ('sangharsh',)),
 ('upay',    'उपाय (विस्तार से)', 'Remedies (Upay) in Detail', ('upay',)),
 ('conc',    'निष्कर्ष', 'Conclusion', ('nishkarsh',)),
]
# book-plus technical part: (source key, in khand 1 or 3)
TECH21 = [(1, 'avak'), (1, 'tara'), (3, 'kp'), (3, 'panchdha'), (1, 'shodash'), (1, 'charts'), (1, 'sudarshan'), (3, 'shadbala'),
          (3, 'ashtak'), (3, 'sarani'), (1, 'vim'), (1, 'adpd'), (1, 'yogini'), (1, 'sadetab'), (3, 'gtable')]

# traditional number and direction associations of the seven planets (information, not a promise)
NUM = {'Sun': 1, 'Moon': 2, 'Jupiter': 3, 'Mercury': 5, 'Venus': 6, 'Saturn': 8, 'Mars': 9}
DIR = {'Sun': ('पूर्व', 'East'), 'Moon': ('उत्तर-पश्चिम', 'North-West'), 'Mars': ('दक्षिण', 'South'), 'Mercury': ('उत्तर', 'North'),
       'Jupiter': ('उत्तर-पूर्व', 'North-East'), 'Venus': ('दक्षिण-पूर्व', 'South-East'), 'Saturn': ('पश्चिम', 'West')}

BOOK_CSS = """
@page{size:A4;margin:20mm 16mm 18mm 16mm;background:none;
 @bottom-left{content:"kundali.lifebook · Report __V__";font:600 8.6pt Mukta,sans-serif;color:#5E1224;vertical-align:top;padding-top:2.6mm}
 @bottom-center{content:counter(page);font:600 9pt Mukta,sans-serif;color:#5E1224;vertical-align:top;padding-top:2.6mm}
 @bottom-right{content:"PRIVATE · __V__";font:700 8.6pt Mukta,sans-serif;color:#D9731A;letter-spacing:.6pt;vertical-align:top;padding-top:2.6mm}}
@page cover{margin:0;background:none;@bottom-left{content:none}@bottom-center{content:none}@bottom-right{content:none}}
.cover.bkc{background:radial-gradient(120% 80% at 50% 0%,#7a1a30 0%,#5E1224 55%,#430c19 100%);color:#FBF6EC}
.cover.bkc .f1{border:1.6pt solid #D9B25A;inset:9mm;border-radius:1.5mm}.cover.bkc .f2{border:.5pt solid #D9B25A;inset:11.4mm;border-radius:1mm}.cover.bkc .f3{display:none}
.bkc .in{inset:18mm 16mm 16mm}
.bkc .brand{font:600 9.6pt Mukta,sans-serif;letter-spacing:.32em;color:#D9B25A;margin-top:2mm}
.bkc .brand2{font:500 12pt 'Noto Serif Devanagari',serif;color:#F3E6C8;margin-top:1mm}
.bkc .nm{font:800 28pt Martel,'Noto Serif Devanagari',serif;color:#FFF6E0;line-height:1.25;margin-top:9mm}
.bkc .sub{font:600 14pt 'Noto Serif Devanagari',Martel,serif;color:#F3E6C8;margin-top:2mm}
.bkc .sub2{font:500 13pt Martel,serif;color:#D9B25A;margin-top:5mm}
.bkc .badge{display:inline-block;margin-top:6mm;padding:1.4mm 6mm;border-radius:20mm;background:linear-gradient(90deg,#c9a24a,#e7c878,#c9a24a);color:#4a0e1c;font:800 9.6pt Mukta,sans-serif;letter-spacing:.14em}
.bkc .chartcard{margin:7mm auto 0;width:74mm;background:#FBF6EC;border-radius:3mm;padding:2.4mm;border:1pt solid #D9B25A}
.bkc .det{margin:7mm auto 0;width:150mm;display:grid;grid-template-columns:1fr 1fr;gap:1.6mm 8mm;text-align:left;font:500 10.2pt Mukta,'Noto Serif Devanagari',sans-serif;color:#F3E6C8}
.bkc .det b{color:#D9B25A;font-weight:700;margin-right:1.2mm}
.bkc .foot{margin-top:auto;width:150mm;border-top:.6pt solid #D9B25A;padding-top:3mm;font:600 9.4pt Mukta,sans-serif;color:#D9B25A;letter-spacing:.1em;display:flex;justify-content:space-between}
.bkc .order{font:500 10pt Mukta,sans-serif;color:#F3E6C8;margin-top:4mm}
.bk h2.h{background:#5E1224;color:#FFF6E0;border:0;border-radius:2.4mm;padding:1.8mm 3mm;margin:6mm 0 2.6mm 0;font-size:13.4pt}
.bk h2.h .n{background:#D9B25A;color:#4a0e1c;min-width:7mm;height:7mm}
.bk h2.h .bien,.bk h2.h .bil{color:#F3E6C8}
.bk .halfhead{text-align:center;font:800 17pt Martel,'Noto Serif Devanagari',serif;color:#5E1224;margin:2mm 0 1mm;padding-bottom:2mm;border-bottom:1.4pt solid #D9B25A}
.bk .halfsub{text-align:center;color:#6b5a52;font:500 10pt Mukta,sans-serif;margin:0 0 3mm}
.bk .sec{margin:0 0 4mm}
.bk .sujhav{background:#FFF3E3;border:.8pt solid #F0C28F;border-left:4pt solid #D9731A}
.bk h3.s{color:#A31B1B}
.bk .twocol{display:grid;grid-template-columns:1fr 1fr;gap:3mm}
.bk .twocol ul{margin:1mm 0 0;padding-left:5mm}
.bk .lucky{display:grid;grid-template-columns:repeat(4,1fr);gap:2.4mm;margin:1mm 0 2.4mm}
.bk .lucky div{background:#FBF6EC;border:.8pt solid #E6D6AE;border-radius:2mm;padding:2mm 2.6mm}
.bk .lucky span{display:block;font:600 8.6pt Mukta,sans-serif;color:#7a5a12;letter-spacing:.04em}
.bk .lucky b{display:block;font:700 11pt Mukta,'Noto Serif Devanagari',sans-serif;color:#5E1224;margin-top:.6mm}
.bk .tocbk{break-after:page}
.bk .tocbk .cols{display:grid;gap:5mm;grid-template-columns:repeat(var(--n,2),1fr)}
.bk .tocbk h3{font:800 11pt Martel,'Noto Serif Devanagari',serif;color:#5E1224;border-bottom:1pt solid #D9B25A;margin:0 0 1.6mm;padding-bottom:1mm}
.bk .tocbk a{display:flex;gap:2mm;align-items:baseline;color:#2B1A14;text-decoration:none;font:500 10pt Mukta,'Noto Serif Devanagari',sans-serif;line-height:1.35;margin:0 0 1.1mm}
.bk .tocbk a b{flex:0 0 7mm;color:#5E1224;font-weight:800}
.bk .tocbk .leg{font:500 9pt Mukta,sans-serif;color:#6b5a52;margin-top:3mm}
.bk .techhead{break-before:page}
.bk .note{font:500 10pt Mukta,sans-serif;color:#5b4a40;background:#F7F1E6;border-left:3.5pt solid #B8902F;border-radius:1.6mm;padding:1.8mm 3.5mm;margin:2mm 0}
@media screen{.bkcw{margin:0 -16mm 12mm}}
@media screen and (max-width:640px){
 .bkcw{margin:0 calc(-1*clamp(12px,4vw,24px)) 8mm}
 .cover.bkc{width:auto!important;height:auto!important;min-height:0;padding:0}
 .cover.bkc .f1{inset:10px;border-radius:6px}.cover.bkc .f2{inset:14px}
 .cover.bkc .in{position:relative;inset:auto;padding:84px 22px 26px;align-items:center}
 .bkc .nm{font-size:25px;margin-top:20px}.bkc .sub{font-size:15px}.bkc .sub2{font-size:14px}.bkc .badge{font-size:11px;letter-spacing:.08em;padding:6px 14px;max-width:100%}
 .bkc .chartcard{width:min(72vw,260px);margin-top:20px}.bkc .det{width:100%;grid-template-columns:1fr;font-size:13.5px;gap:6px;margin-top:20px}
 .bkc .foot{width:100%;flex-direction:column;gap:2px;font-size:11px;margin-top:22px}.bkc .brand{font-size:11px;letter-spacing:.2em}.bkc .brand2{font-size:14px}
 .bk h2.h{font-size:clamp(15.5px,4.5vw,18px);padding:8px 10px;margin:22px 0 10px;align-items:center}.bk h2.h .n{min-width:26px;height:26px;font-size:12px}
 .bk .halfhead{font-size:20px}.bk .twocol{grid-template-columns:1fr}.bk .lucky{grid-template-columns:1fr 1fr}
 .bk .tocbk .cols{grid-template-columns:1fr}.bk .tocbk a{font-size:14px;margin-bottom:6px}
 .bk p,.bk .formal,.bk .saral,.bk .sujhav{text-align:left;overflow-wrap:anywhere}
}
@media print{.bk .tocbk .cols{grid-template-columns:repeat(var(--n,2),1fr)}}
"""

def _x(s): return _h.escape(str(s), quote=False)

class _Collect(WebReport):
    """WebReport whose sec() records (title, body) by key instead of rendering, so the book layout can place each
    block of rule-based text where its chapter belongs."""
    def sec(s, khand_no, key, title, body, newpage=False, num=True):
        s.TOC.append((khand_no, key, title)); s.SECS[(khand_no, key)] = (title, body); return ''

def _reader(F, c, pj, tr, now, inp, L, partner, bi_mode=False):
    if L == 'bi' and bi_mode:
        X = zipx(_fix_caution(build_X(F, 'hi', inp['name_hi'], inp['name_en'], inp['gender']), 'hi'),
                 _fix_caution(build_X(F, 'en', inp['name_hi'], inp['name_en'], inp['gender']), 'en'))
    else:
        X = _fix_caution(build_X(F, L, inp['name_hi'], inp['name_en'], inp['gender']), L)
    lg = Lg(L)
    R = _Collect(c, pj, tr, None, now, now.date(), lg, X, F); R.SECS = {}
    R.P = make_P(F, R, lg, inp); R.partner = partner; R.inp = inp
    return R

def _strength_body(R):
    X, lg = R.X, R.lg; g = lg.g; t = lg.t; EK = X['EK']
    st = ''.join(f'<li>{g(x)}</li>' for x in EK['strengths'])
    ca = ''.join(f'<li>{g(x)}</li>' for x in EK['cares'])
    return (f'<div class="versus"><div class="box o"><h4 style="color:{FUT}">{g(t("ताक़त","Strengths"))}</h4><ul>{st}</ul></div>'
            f'<div class="box s"><h4 style="color:#8a2a1c">{g(t("ध्यान देने की जगहें","Where to take care"))}</h4><ul>{ca}</ul></div></div>'
            + saral(g(EK['saral'])))

def _lucky_body(R):
    c, lg, X = R.c, R.lg, R.X; g = lg.g; t = lg.t; EK = X['EK']
    a = c.avakahada(); lords = [LORD[c.lagna], a['rashi_lord']]
    ns = sorted({NUM[p] for p in lords if p in NUM})
    dirs = []
    for p in lords:
        if p in DIR and DIR[p] not in dirs: dirs.append(DIR[p])
    num = ', '.join(str(n) for n in ns)
    dr = ', '.join(t(*d) if False else (d[0] if lg.L == 'hi' else d[1]) for d in dirs)
    box = lambda lab, val: f'<div><span>{g(lab)}</span><b>{g(val)}</b></div>'
    o = ('<div class="lucky">' + box(t('शुभ अंक', 'Lucky numbers'), num) + box(t('शुभ रंग', 'Lucky colours'), EK['colors'])
         + box(t('शुभ दिन', 'Lucky days'), EK['days']) + box(t('दिशा', 'Direction'), dr) + '</div>')
    o += f'<p class="formal">{g(t("अंक और दिशा लग्न-स्वामी और चंद्र-राशि के स्वामी की परंपरागत पहचान से लिए गए हैं; रंग और दिन कुंडली के बलवान ग्रहों से। ये सुझाव हैं, कोई गारंटी नहीं।", "Numbers and direction come from the traditional signs of the ascendant lord and the Moon-sign lord; colours and days come from the strong planets of the chart. They are suggestions, not guarantees."))}</p>'
    return o

def _heading(n, key, title, cls=''):
    return f'<h2 class="h{cls}" id="{key}"><span class="n">{n}</span><span class="gen">{title}</span></h2>'

def _sections(R, spec, bookplus, partner, half, start=1):
    """-> (html, toc rows [(n, key, title)])"""
    L = R.lg.L; g = R.lg.g; ti = 0 if L == 'hi' else 1
    cls = '' if half == 0 else ' x'
    out, toc = '', []; n = start
    for key, thi, ten, src in spec:
        if src == 'guna' and not partner: continue
        title = thi if ti == 0 else ten
        if key == 'strength': body = _strength_body(R)
        elif key == 'lucky': body = _lucky_body(R)
        elif src == 'guna': body = guna_sec(R)[1]
        else:
            body = ''
            for i, k in enumerate(src):
                got = R.SECS.get((2, k))
                if not got: continue
                sub, b = got
                if len(src) > 1 and i > 0:
                    sub_plain = sub if '<' in sub else g(sub)
                    b = h3(sub_plain) + b
                body += b
        sid = f'{"hi" if half == 0 and R.lg.L != "en" else "en"}_{key}'
        out += f'<div class="sec" id="{sid}">{_heading(n, sid + "_h", title, cls)}{body}</div>'
        toc.append((n, sid, title)); n += 1
    return out, toc

def _cover(R, ver_label, vn):
    c, lg, P, L = R.c, R.lg, R.P, R.lg.L; g = lg.g; t = lg.t
    b, it = chart_items_std(c, 1, 'Asc')
    a = c.avakahada(); loc = c.local
    nm_hi, nm_en = R.inp['name_hi'], R.inp['name_en']
    child = R.F.child
    name_hi = f'चि. {nm_hi}' if child else f'{nm_hi} जी'
    kind_hi, kind_en = 'संपूर्ण जन्म कुंडली फलादेश', 'Complete Birth Chart Reading'
    ph, pe = R.inp['place_short_hi'], R.inp['place_short_en']
    def row(lab_hi, lab_en, hi, en):
        return f'<div><b>{lab_hi if L != "en" else lab_en}</b>{hi if L != "en" else en}</div>'
    mon = MON_HI[loc.month - 1]
    from ..lex import MON_EN
    d_hi_ = f'{loc.day} {mon} {loc.year}'; d_en_ = f'{loc.day} {MON_EN[loc.month-1]} {loc.year}'
    t_ = f'{(loc.hour % 12) or 12}:{loc.minute:02d} {"am" if loc.hour < 12 else "pm"}'
    det = ''.join([
        row('जन्म तिथि:', 'Date of birth:', d_hi_, d_en_),
        row('समय:', 'Time:', t_, t_),
        row('स्थान:', 'Place:', ph, pe),
        row('लग्न:', 'Ascendant:', SH[c.lagna], SIGN_EN[c.lagna]),
        row('चंद्र राशि:', 'Moon sign:', f'{SH[a["rashi"]]}, {NAK_HI[a["nak"]]}', f'{SIGN_EN[a["rashi"]]}, {NAK_EN_[a["nak"]]}'),
        row('दशा:', 'Dasha:', f'{PL_HI[R.F.cur_md[0]]}–{PL_HI[R.F.cur_ad[1]]}', f'{R.F.cur_md[0]}–{R.F.cur_ad[1]}')])
    prep = R.PREPARED; prep_hi = f'{prep.day} {MON_HI[prep.month-1]} {prep.year}'; prep_en = f'{prep.day} {MON_EN[prep.month-1]} {prep.year}'
    head_hi = f'<div class="nm">{g(name_hi)}</div><div class="sub">{g(kind_hi)}</div>'
    head_en = f'<div class="sub2">{g(nm_en + " · " + kind_en)}</div>'
    if L == 'en': head_hi = f'<div class="nm">{g(nm_en)}</div><div class="sub">{g(kind_en)}</div>'; head_en = ''
    order = {'hi': 'हिंदी में पूरा फलादेश', 'en': 'Complete reading in English', 'bi': 'हिंदी पहले, फिर English · Hindi first, then English'}[L]
    return f'''<div class="bkcw"><div class="cover bkc gen"><div class="f1"></div><div class="f2"></div><div class="in">
<div class="brand">{BRAND_EN}</div><div class="brand2">{BRAND_HI}</div>
{head_hi}{head_en}
<div class="badge">JANMA PATRIKA BOOK · जन्म-पत्रिका पुस्तक</div>
<div class="chartcard">{north_chart_std(b, it, 300, 300, fs=16, numfs=12)}</div>
<div class="det">{det}</div>
<div class="order">{g(order)}</div>
<div class="foot"><span>PRIVATE</span><span>{g(("तैयार: " + prep_hi) if L == "hi" else ("Prepared: " + prep_en) if L == "en" else ("तैयार: " + prep_hi + " · Prepared " + prep_en))}</span><span>V{vn}</span></div>
</div></div></div>'''

from ..engine import NAK_HI
from ..lex import NAK_EN as NAK_EN_, MON_EN

def _toc(halves, tech, bookplus, L):
    """halves: [(label_hi, label_en, toc rows)]; tech: [(label, key)]"""
    cols = ''
    for lab, rows in halves:
        cols += f'<div><h3>{lab}</h3>' + ''.join(f'<a href="#{k}"><b>{n}</b><span>{_x(t)}</span></a>' for n, k, t in rows) + '</div>'
    if tech:
        cols += f'<div><h3>तकनीकी · Technical</h3>' + ''.join(f'<a href="#{k}"><b>{n}</b><span>{t}</span></a>' for n, k, t in tech) + '</div>'
    ncol = len(halves) + (1 if tech else 0)
    leg = {'hi': 'हर अध्याय के अंत में सुझाव बॉक्स है।', 'en': 'Every chapter ends with a suggestion box.',
           'bi': 'भूत / Past · वर्तमान / Present · भविष्य / Future · हर अध्याय के अंत में सुझाव / Suggestion box after every chapter'}[L]
    return (f'<div class="tocbk pb gen" id="toc" style="--n:{ncol}">{h2("विषय-सूची · Contents" if L == "bi" else ("विषय-सूची" if L == "hi" else "Contents"), center=True)}'
            f'<div class="cols">{cols}</div><p class="leg">{leg}</p></div>')

def build(inp, L='en', now=None, computed=None, ver='bk'):
    inp = norm_input(inp); now = now or dt.datetime.now()
    c, pj, tr, F = computed or compute(inp, now)
    bookplus = ver in ('bookplus', 'bkc'); vn = '2' if ver == 'bkc' else ('2.1' if bookplus else '2')   # bkc = book combined: book-plus content, book label
    partner = None
    if inp.get('partner'):
        q = dict(inp['partner']); q['name_en'] = ' '.join(w[:1].upper() + w[1:] for w in q['name_en'].split())
        q['name_hi'] = q.get('name_hi') or _name_hi(q['name_en'])
        pc = make_chart(q['name_en'], q['Y'], q['M'], q['D'], q['h'], q['mi'], q.get('s', 0), q['tz'], q['lat'], q['lon'], q.get('place_en', ''))
        partner = dict(av=pc.avakahada(), name_hi=q['name_hi'], name_en=q['name_en'], gender=q['gender'], c=pc)
    spec = LIFE + (EXTRA21 if bookplus else []) + TIME + (FOCUS21 if bookplus else []) + END
    # front: the language-level reader (bilingual for 'bi'): cover, birth details, technical tables
    RL = _reader(F, c, pj, tr, now, inp, L, partner, bi_mode=True)
    k1 = RL.khand1()
    janma = RL.SECS[(1, 'janma')][1]; graha = RL.SECS[(1, 'graha')][1]
    janma_t = RL.SECS[(1, 'janma')][0]; graha_t = RL.SECS[(1, 'graha')][0]
    cover = _cover(RL, vn, vn)
    # chapters, Hindi first then English
    langs = ['hi', 'en'] if L == 'bi' else [L]
    body, tocs, labs = '', [], []
    for hi_, lg_ in enumerate(langs):
        Rh = _reader(F, c, pj, tr, now, inp, lg_, partner)
        Rh.khand2 = None
        from ..report import khand2 as _k2
        _k2(Rh)
        sec_html, toc = _sections(Rh, spec, bookplus, partner, hi_)
        head = ('हिंदी · सरल भाषा में फलादेश', 'Hindi · Plain-language reading') if lg_ == 'hi' else ('English · Plain-language reading', None)
        if lg_ == 'hi': hh, hs = 'हिंदी · सरल भाषा में फलादेश', 'पहले हिंदी, फिर English' if L == 'bi' else ''
        else: hh, hs = 'English · Plain-language reading', ''
        half_html = f'<div class="halfhead">{hh}</div>{("<div class=halfsub>" + hs + "</div>") if hs else ""}{sec_html}'
        if lg_ == 'en': half_html = i18n.translate(half_html, 'en')   # fixed labels in English; the bilingual pass below must not touch this half
        body += f'<div class="half gen{" pb" if hi_ else ""}">{half_html}</div>'
        tocs.append((('हिंदी' if lg_ == 'hi' else 'English'), toc)); labs.append(lg_)
        Rlast = Rh
    # technical part + appendix (book-plus) / appendix (book)
    tech_html, tech_toc = '', []
    if bookplus:
        RT = RL
        k3 = RT.khand3(*k3args(RT))
        tech_html = '<div class="techhead gen"><div class="halfhead">तकनीकी भाग · Technical part</div><div class="halfsub">तालिकाएँ और कुंडलियाँ सीधे गणना से बनी हैं · Tables and charts come straight from the calculation</div></div>'
        for i, (kh, key) in enumerate(TECH21, 1):
            ttl, b = RT.SECS[(kh, key)]
            if L != 'hi': ttl = i18n.translate(ttl, L)   # titles sit inside gen spans, which the page-level pass skips
            tid = f'tech_{key}'
            tech_html += f'<div class="sec" id="{tid}">{_heading("T" + str(i), tid + "_h", ttl)}{b}</div>'
            tech_toc.append((f'T{i}', tid, ttl))
    dn = RL.SECS.get((3, 'dashanote')); pd = RL.SECS.get((3, 'paddhati'))
    if not bookplus: RL.khand3(*k3args(RL)); dn = RL.SECS.get((3, 'dashanote')); pd = RL.SECS.get((3, 'paddhati'))
    ap_title = 'परिशिष्ट: गणना की जाँच और सीमाएँ · Appendix: how this was calculated'
    gen_note = ('<div class="note gen"><b>यह रिपोर्ट कैसे बनी:</b> सभी गणनाएँ (लाहिरी अयनांश) आपके दिए जन्म-विवरण से इसी समय बनी हैं। फलादेश के वाक्य नियमों पर आधारित हैं, किसी ज्योतिषी के हाथ से लिखे नहीं। '
                '<br><b>How this was made:</b> All calculations (Lahiri ayanamsa) were made now from the birth details you entered. The reading sentences are rule-based, not hand-written by an astrologer. Nothing about your birth details is stored.</div>')
    appendix = f'<div class="sec pb" id="appx">{_heading("A", "appx_h", ap_title)}{gen_note}{(dn[1] if dn else "")}{(pd[1] if pd else "")}</div>'
    tech_toc.append(('A', 'appx', 'परिशिष्ट · Appendix'))
    if not bookplus:   # book: the appendix is the last row of the last language column
        tocs[-1][1].append(('A', 'appx', 'परिशिष्ट' if langs[-1] == 'hi' else 'Appendix'))
    toc_html = _toc(tocs, tech_toc if bookplus else [], bookplus, L)
    # birth details block (facts only)
    jp = (f'<div class="sec" id="bkjp">{_heading("ॐ", "bkjp_h", "जन्म विवरण और ग्रह-स्थिति · Birth details and planets")}{janma}</div>')
    gr = f'<div class="sec" id="bkgr">{graha}</div>'
    pages = cover + '<div class="bk">' + toc_html + f'<div class="bkfront pb">{jp}{gr}</div>' + body + tech_html + appendix + '</div>'
    hdr = RL.P['hdr']
    css_ = i18n.page_css(css(hdr), L)
    css_ = css_[css_.index('\nhtml{'):]
    title = f'{hdr} · Report V{vn}'
    html = (f'<!doctype html><html lang="{"en" if L == "en" else "hi"}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{_x(title)}</title><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            '<link href="https://fonts.googleapis.com/css2?family=Martel:wght@400;600;700;800&family=Mukta:wght@400;500;600;700&family=Noto+Serif+Devanagari:wght@400;600;700&display=swap" rel="stylesheet">'
            f'<style>{css_}{i18n.EXTRA_CSS}{BOOK_CSS.replace("__V__", "V" + vn)}</style></head><body>{pages}</body></html>')
    html = i18n.translate(html, L)
    return html, RL

def build_book(inp, L='en', now=None, computed=None, pages=None): return build(inp, L, now, computed, 'bk')
def build_book_plus(inp, L='en', now=None, computed=None, pages=None): return build(inp, L, now, computed, 'bookplus')
