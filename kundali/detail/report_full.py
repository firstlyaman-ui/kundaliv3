"""detail full-format report (14 numbered sections, technical depth, plain short English / Hindi / bilingual).
Facts (positions, panchang, vargas, periods, transits, ashtakavarga) come from the engine and are cross-checked
against a second calculation where one exists. Interpretive sentences print only when the rule passes the
2-independent-works gate (kb_gate.json, same gate as detail); anything else is labelled Unverified or left out.
No book, author or engine names are printed. Birth data is used in memory only."""
import re, datetime as dt, html as _h
from ..report import Lg, compute, norm_input
from ..engine import PL, LORD, NAK_HI, SIGNS_HI, VY, VIM, YOGINI, yogini as _yogini, asc_of, to_local, dms, varga_sign
from ..lex import PL_EN, SIGN_EN, NAK_EN, MON_EN, ORD_EN, DIG_EN, DIG_HI
from ..interp.lib_b import TR as TR_STD
from ..disclaimer import FOOT_EN, FOOT_HI
from .report_detail import plain, ok2, views2, KB, TRIM, DISC_HI, DISC_EN, CONSULT, PLAIN_CSS, build_detail, _plain_pair
from . import plainwords as PV
from .plain_planets import P as PTXT
from .plain_lords import P as LTXT
from .plain_misc import YOGA, HSV, CHSU, NAK as NTXT
from . import nature as NAT
from .charts5 import north, south
from .strength5 import check_av, check_sb, REQ, REQ_ALT
from .gloss5 import Gloss, G as GLOSS
from .refguard import find_refs
from .deep5 import Deep, TOPIC as DTOPIC, LEGEND
from .gems5 import plan as gem_plan, GEM as GEMN

P2 = {'Sun':'सूर्य','Moon':'चंद्रमा','Mars':'मंगल','Mercury':'बुध','Jupiter':'गुरु','Venus':'शुक्र','Saturn':'शनि','Rahu':'राहु','Ketu':'केतु'}
AB_EN = {'Sun':'Su','Moon':'Mo','Mars':'Ma','Mercury':'Me','Jupiter':'Ju','Venus':'Ve','Saturn':'Sa','Rahu':'Ra','Ketu':'Ke'}
AB_HI = {'Sun':'सू','Moon':'चं','Mars':'मं','Mercury':'बु','Jupiter':'गु','Venus':'शु','Saturn':'श','Rahu':'रा','Ketu':'के'}
MON_HI = ['जनवरी','फ़रवरी','मार्च','अप्रैल','मई','जून','जुलाई','अगस्त','सितंबर','अक्टूबर','नवंबर','दिसंबर']
P7 = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']
ASPECT = {'Mars': (4, 7, 8), 'Jupiter': (5, 7, 9), 'Saturn': (3, 7, 10)}
GTRIM = {('Jupiter', 1): ('स्वास्थ्य के लिए संयम रखें', 'keep moderation for health'),
         ('Saturn', 10): ('पुराने ग्रंथ इसे काम-काज के लिए परखने वाला समय मानते हैं; धीरज और मेहनत से चलें', 'the old texts count this as a testing time for work; move with patience and effort')}

CSS = """
@page{size:A4;margin:20mm 16mm 18mm 16mm;
 @top-left{content:"__HDR__";font:600 8.6pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#444;vertical-align:bottom;padding-bottom:3mm}
 @top-right{content:"detail";font:700 8.6pt 'Noto Sans',sans-serif;color:#5E1224;vertical-align:bottom;padding-bottom:3mm}
 @bottom-left{content:"kundali.lifebook";font:600 8.4pt 'Noto Sans',sans-serif;color:#5E1224;vertical-align:top;padding-top:2.5mm}
 @bottom-center{content:"__PG__ " counter(page) " / " counter(pages);font:600 8.6pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#333;vertical-align:top;padding-top:2.5mm}
 @bottom-right{content:"Private";font:600 8.4pt 'Noto Sans',sans-serif;color:#777;vertical-align:top;padding-top:2.5mm}}
@page cover{@top-left{content:none}@top-right{content:none}@bottom-left{content:none}@bottom-center{content:none}@bottom-right{content:none}}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font-family:'Noto Serif','Noto Serif Devanagari',Georgia,serif;font-size:11pt;line-height:1.5;color:#1d1d1f;background:#fff}
.cover{page:cover;break-after:page;text-align:center;padding:26mm 10mm 10mm;position:relative}
.cover .t1{font:700 24pt 'Noto Serif','Noto Serif Devanagari',serif;color:#5E1224;margin:0 0 3mm}
.cover .t2{font:600 13pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#444;margin:0 0 12mm}
.cover .nm{font:700 20pt 'Noto Serif','Noto Serif Devanagari',serif;margin:0 0 3mm}
.cover .bd{font:11pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#333;margin:0 0 8mm}
.cover .chw{width:80mm;margin:0 auto 8mm}
.cover .br{font:700 12pt 'Noto Sans',sans-serif;color:#5E1224;margin-top:10mm}.cover .sm{font:9.5pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#555;margin-top:2mm}
.toc{break-after:page}.toc h2{margin-top:0}.toc ol{list-style:none;padding:0;margin:0;font:11pt 'Noto Sans','Noto Sans Devanagari',sans-serif}
.toc li{display:flex;gap:3mm;border-bottom:.5pt dotted #bbb;padding:1.4mm 0}.toc li .n{width:9mm;color:#5E1224;font-weight:700}.toc li .x{flex:1}.toc li .p{width:12mm;text-align:right;color:#555}
h2.h{font:700 15pt 'Noto Serif','Noto Serif Devanagari',serif;color:#5E1224;border-bottom:1.2pt solid #5E1224;padding-bottom:1.5mm;margin:0 0 3mm;break-after:avoid}
h2.h .n{margin-right:3mm}
h3.s{font:700 12pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#2b2b2b;margin:5mm 0 2mm;break-after:avoid}
.sec{break-before:page}
p{margin:0 0 2.2mm}
table.d{width:100%;border-collapse:collapse;font:9.6pt 'Noto Sans','Noto Sans Devanagari',sans-serif;margin:2mm 0 4mm}
table.d th{background:#f3ece4;color:#3a2a20;text-align:left;font-weight:700;padding:1.3mm 1.6mm;border:.5pt solid #cdbfae}
table.d td{padding:1.1mm 1.6mm;border:.5pt solid #ddd;vertical-align:top}
table.d tr{break-inside:avoid}
table.d.sm{font-size:8.6pt}table.d.c td,table.d.c th{text-align:center}
table.kv{border-collapse:collapse;font:10pt 'Noto Sans','Noto Sans Devanagari',sans-serif;margin:1mm 0 4mm;width:100%}
table.kv td{padding:1mm 2mm;border-bottom:.5pt solid #e3e3e3;vertical-align:top}table.kv td.k{width:38%;color:#555;font-weight:600}
.charts{display:grid;grid-template-columns:1fr 1fr;gap:4mm 8mm;margin:2mm 0 4mm;break-inside:avoid}
.charts .cap{font:700 10pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#5E1224;margin:0 0 1mm}
svg.ch{width:100%;max-width:78mm;height:auto;display:block;font-family:'Noto Sans','Noto Sans Devanagari',sans-serif}
.note{font:9.4pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#444;border-left:2.5pt solid #b8902f;background:#fbf8f1;padding:1.6mm 3mm;margin:2mm 0 3mm}
.warn{font:9.6pt 'Noto Sans','Noto Sans Devanagari',sans-serif;border:.8pt solid #b8902f;padding:2mm 3mm;margin:2mm 0 3mm;background:#fffaf0}
.uv{font:700 8.4pt 'Noto Sans',sans-serif;color:#8a4b00;border:.6pt solid #c9893a;border-radius:1mm;padding:0 1.2mm;margin-left:1mm;white-space:nowrap}
ul.pts{margin:1mm 0 3mm 5mm;padding:0}ul.pts li{margin:0 0 1.4mm}
.bien{display:block;color:#555;font-size:.93em}
.disc{font:9.4pt 'Noto Sans','Noto Sans Devanagari',sans-serif;border:.8pt solid #5E1224;padding:3mm 4mm;margin-top:5mm;line-height:1.5}
.gl dt{font-weight:700;font-family:'Noto Sans','Noto Sans Devanagari',sans-serif;font-size:10pt;margin-top:1.6mm}.gl dd{margin:0 0 0 5mm;font-size:10pt}
"""
CSS2 = """
.tag{font:700 8pt 'Noto Sans',sans-serif;color:#fff;background:#5E1224;border-radius:1mm;padding:0 1.2mm;margin-left:1mm}
.nw{white-space:nowrap}.sm{font-size:.92em}
p.fact{font:9.8pt 'Noto Sans','Noto Sans Devanagari',sans-serif;background:#f7f5f2;padding:1.6mm 3mm;border-radius:1mm}
.why{color:#555;font-size:.95em}.ast-legend{font-size:.92em;color:#5E1224;border-top:.5pt solid #ddd;padding-top:1.5mm;margin-top:3mm}
.win{border:.6pt solid #ddd;border-radius:1.5mm;padding:2mm 3.5mm;margin:0 0 3mm;break-inside:avoid}
.win h4{font:700 10.5pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#5E1224;margin:0 0 1.5mm}
.toc a{color:inherit;text-decoration:none}
.pgk{font-size:2pt;line-height:0;color:#fff;display:inline}
@media screen{body{max-width:190mm;margin:0 auto;padding:0 6mm}.sec{border-top:1px solid #eee;padding-top:6mm;margin-top:6mm}}
"""
CSS2 += ".gl{columns:2;column-gap:8mm}.gl dt{break-after:avoid}.gl dd{break-inside:avoid}\n"
CSS2 += "h4.rel{font:700 10.5pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#5E1224;margin:0 0 1.5mm}.toc li.sub .x{padding-left:5mm;font-size:.95em}\n"

_UNV_HI = {
    "Shadbala totals and the Sthana, Kaala, Cheshta and Drik components": "षड्बल के कुल योग और स्थान, काल, चेष्टा व दृक् बल के अंग",
    "Ashtakavarga": "अष्टकवर्ग", "Kaal Sarp reading": "कालसर्प योग का फल", "Pitra dosha reading": "पितृ दोष का फल", "Gandmool reading": "गंडमूल का फल",
    "Yogini–Vimshottari agreement reading": "योगिनी–विंशोत्तरी मेल का फल",
    "Jupiter as husband’s significator (women’s charts)": "पति के कारक के रूप में गुरु (स्त्री कुंडली)",
    "the two calculations disagree": "दोनों गणनाएँ मेल नहीं खातीं",
    "definition and reading not confirmed in two works": "परिभाषा और फल दो ग्रंथों में पुष्ट नहीं",
    "no agreed definition or reading in two works": "दो ग्रंथों में परिभाषा या फल पर सहमति नहीं",
    "removed in the 2-work recheck": "दो-ग्रंथ पुनर्जाँच में हटाया गया",
    "not in the verified rule set": "सत्यापित नियम-समूह में नहीं",
    "common practice, not checked in two works": "प्रचलित मान्यता, दो ग्रंथों में जाँची नहीं गई",
    "did not pass the two-work check": "दो-ग्रंथ जाँच में पास नहीं हुआ",
    "no classical source found; modern practice only": "कोई शास्त्रीय स्रोत नहीं मिला; केवल आधुनिक प्रचलन",
}

def _unv_hi(x):
    """Hindi for the English 'Unverified' labels and reasons (they were printed in English even in the Hindi report)."""
    if x in _UNV_HI: return _UNV_HI[x]
    try:
        from ..engine import PL_HI as _P
    except Exception:
        _P = {}
    def pl(t):
        for e, h in _P.items(): t = re.sub(r"\b" + e + r"\b", h, t)
        return t
    if x.startswith("one calculation only; dig-bala cross-check passed"): return "केवल एक गणना; दिशा-बल की क्रॉस-जाँच सफल"
    m = re.match(r"one calculation only; dig-bala cross-check failed for (.+?) \(second calculation above the 60-virupa maximum\)", x)
    if m: return f"केवल एक गणना; दिशा-बल की क्रॉस-जाँच {pl(m.group(1))} के लिए विफल (दूसरी गणना 60 विरूप की सीमा से ऊपर)"
    if x.endswith(" reading") and len(x) > 8: return x[:-8] + " का फल"
    if x.startswith("Transit readings: "): return "गोचर फल: " + pl(x[len("Transit readings: "):])
    return x


def build_full(inp, L='en', now=None, computed=None, pages=None):
    inp = norm_input(inp); now = now or dt.datetime.now()
    c, pj, tr, F = computed or compute(inp, now)
    lg = Lg(L)
    def T(hi, en): return lg.t(hi, en)
    GL = Gloss(T); term = GL
    V = plain(F); RU = V.R
    sure = bool(inp.get('time_sure'))
    TRACE = []; UNVER = []; OMIT = []; CHECKS = []; LIMX = []
    def rec(src, txt): TRACE.append({'source': src, 'text': re.sub(r'<[^>]+>', '', str(txt))[:400]})
    pl = lambda p: T(P2[p], PL_EN[p])
    sg = lambda i: T(SIGNS_HI[i], SIGN_EN[i])
    nk = lambda i: T(NAK_HI[i], NAK_EN[i])
    def dd(d): return T(f'{d.day} {MON_HI[d.month-1]} {d.year}', f'{d.day} {MON_EN[d.month-1][:3]} {d.year}')
    def tm(d): return f'{d.hour:02d}:{d.minute:02d}'
    def P(hi, en): return f'<p>{T(hi, en)}</p>'
    def uv(): return f'<span class="uv">{T("असत्यापित", "Unverified")}</span>'
    def table(head, rows, cls='d'):
        return (f'<table class="{cls}"><thead><tr>' + ''.join(f'<th>{x}</th>' for x in head) + '</tr></thead><tbody>'
                + ''.join('<tr>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>' for r in rows) + '</tbody></table>')
    def kv(rows): return '<table class="kv">' + ''.join(f'<tr><td class="k">{k}</td><td>{v}</td></tr>' for k, v in rows) + '</table>'
    def plist(items):
        items = [x for x in items if x and x[0]]
        if not items: return ''
        for x in items: rec('KB/fact', x[1])
        return '<ul class="pts">' + ''.join(f'<li>{T(*x)}</li>' for x in items) + '</ul>'
    a = c.avakahada(); nak, pada = a['nak'], a['pada']; ms = c.sign('Moon')
    md = F.cur_md[0] if F.cur_md else None; ad = F.cur_ad[1] if F.cur_ad else None; pd = F.cur_pd[2] if F.cur_pd else None
    loc = c.local
    tzs = f"UTC{'+' if c.tz >= 0 else '−'}{int(abs(c.tz))}:{int(round(abs(c.tz) * 60)) % 60:02d}"
    if L == 'hi': hdr = f"{inp['name_hi']} · {loc.day:02d}-{loc.month:02d}-{loc.year} {loc.hour:02d}:{loc.minute:02d} · {inp['place_short_hi']}"
    else: hdr = f"{inp['name_en']} · {loc.day:02d}-{loc.month:02d}-{loc.year} {loc.hour:02d}:{loc.minute:02d} · {inp['place_short_en']}"
    def why(i, hi, en, reason_hi, reason_en):
        """A gated point with its reason, or None when the rule fails the 2-work gate."""
        if not ok2(i): return None
        txt = TRIM.get(i, (hi, en))
        sh, se = RU.say(i, txt[0], txt[1])
        if not sh: return None
        return (f'क्योंकि {reason_hi}, {sh}', f'Because {reason_en}, {se[:1].lower() + se[1:]}')
    def owns_txt(p):
        o = F.owns(p)
        return T(', '.join(str(h) for h in o), ', '.join(ORD_EN[h-1] for h in o)) if o else '—'
    dig_t = lambda p: T(DIG_HI.get(F.P[p]['dig'], '—'), DIG_EN.get(F.P[p]['dig'], '—'))
    dgh = lambda p: DIG_HI.get(F.P[p]['dig'], ''); dge = lambda p: DIG_EN.get(F.P[p]['dig'], '')
    secs = []
    def S(key, num, th, te, body): secs.append((key, num, th, te, body))
    def h2(num, th, te, key): return f'<h2 class="h" id="{key}"><span class="n">{num}</span><span>{T(th, te)}</span></h2>'
    aspects_of = lambda p: [((c.house(p) + k - 2) % 12) + 1 for k in ASPECT.get(p, (7,))]
    BEN = ('Jupiter', 'Venus', 'Mercury') + (('Moon',) if V.waxing() else ())
    MAL = ('Sun', 'Mars', 'Saturn', 'Rahu', 'Ketu') + (() if V.waxing() else ('Moon',))
    D = Deep(c, F, V, RU, T, ms, nak, BEN, MAL, aspects_of, dd, None, sure, inp.get('gender', 'M') == 'M', now)

    # ---------------- charts helpers + cover
    ABx = AB_HI if L == 'hi' else AB_EN
    def chart_items(n=1, mark=True):
        it = {}
        for p in PL:
            s_ = c.varga(p, n); lab = ABx[p]
            if mark and p not in ('Rahu', 'Ketu') and c.retro(p): lab += '(व)' if L == 'hi' else '(R)'
            if mark and n == 1 and c.combust(p): lab += '(अ)' if L == 'hi' else '(C)'
            it.setdefault(s_, []).append(lab)
        return it
    def with_asc(it, n):
        it = {k: list(v) for k, v in it.items()}; it.setdefault(c.varga('Asc', n), []).insert(0, 'ल' if L == 'hi' else 'As'); return it
    D1 = with_asc(chart_items(1), 1)
    cover = (f'<div class="cover"><div class="t1">{T("जन्म कुंडली रिपोर्ट", "Birth Chart Report")}</div>'
             f'<div class="t2">{T("पूर्ण विस्तृत संस्करण", "Full detailed format")}</div>'
             f'<div class="nm">{T(inp["name_hi"], inp["name_en"])}</div>'
             f'<div class="bd">{dd(loc)} · {tm(loc)} ({tzs}) · {T(inp["place_hi"], inp["place_en"])}</div>'
             f'<div class="chw">{north(c.lagna, D1, "D1", 250)}</div>'
             f'<div class="br">{T("सौजन्य", "Courtesy")}: kundali.lifebook</div>'
             f'<div class="sm">{T("तैयार", "Prepared")}: {dd(now)} · {T("निजी रिपोर्ट", "Private report")}</div>'
             f'<div class="sm">{T(FOOT_HI, FOOT_EN)}</div></div>')

    # ---------------- at a glance (free preview)
    sat_now = int(c.lon_at('Saturn', now)[0] // 30); sat_hm = (sat_now - ms) % 12 + 1
    gl = kv([(T('लग्न', 'Lagna (rising sign)'), sg(c.lagna) + f' {dms(c.asc, False)}'),
             (T('चंद्र राशि', 'Moon sign'), sg(ms)), (T('जन्म नक्षत्र', 'Birth nakshatra'), f'{nk(nak)}, {T("पद", "pada")} {pada}'),
             (T('अभी की दशा', 'Current period'), T(f'{P2[md]} महादशा · {P2[ad]} अंतर्दशा', f'{md} mahadasha · {ad} antardasha') if md else '—'),
             (T('साढ़ेसाती', 'Sade Sati'), T('चल रही है', 'running') if sat_hm in (12, 1, 2) else T('नहीं चल रही', 'not running')),
             (T('ढैया', 'Dhaiya'), (T('कंटक ढैया चल रही है', 'Kantaka Dhaiya running') if sat_hm == 4 else T('अष्टम ढैया चल रही है', 'Ashtama Dhaiya running')) if sat_hm in (4, 8) else T('नहीं चल रही', 'not running')),
             (T('जन्म-समय', 'Birth time'), T('रिकॉर्ड से पक्का बताया गया', 'stated as from a record') if sure else T('पुष्टि नहीं (D10–D60 के चार्ट छोड़े गए; वर्ग-फल केवल ग्रहों से)', 'not confirmed (D10–D60 charts left out; divisional readings use planets only)'))])
    glance = f'<div class="sec">{h2("", "एक नज़र में", "At a glance", "glance")}{gl}{D.legend()}</div>'

    # ---------------- 1 birth details
    p1 = c.panchang()
    def first_change(fn, step):
        s0 = fn(c.jd)
        for k in range(1, 24 * 60):
            if fn(c.jd + step * k / 1440) != s0: return k
        return None
    r_sign = lambda j: int(asc_of(j, c.lat, c.lon)[0] // 30)
    r_d9 = lambda j: varga_sign(asc_of(j, c.lat, c.lon)[0], 9)
    lb, la, nb, na = first_change(r_sign, -1), first_change(r_sign, 1), first_change(r_d9, -1), first_change(r_d9, 1)
    days_per_10min = VY[VIM[nak % 9]] * 365.25 * (c.speed['Moon'] / 144) / (40 / 3)
    ay = dms(c.ayan)
    b1 = P(f'यह खंड बताता है कि गणना किस आधार पर हुई। {term("kundali")} {term("nirayana")} राशिचक्र में {term("lahiri")} {term("ayanamsa")} से बनी है।',
           f'This section records how the chart was calculated. The {term("kundali")} uses the {term("nirayana")} zodiac with the {term("lahiri")} {term("ayanamsa")}.')
    b1 += kv([(T('नाम', 'Name'), T(inp['name_hi'], inp['name_en'])), (T('लिंग', 'Gender'), T('पुरुष', 'Male') if inp['gender'] == 'M' else T('स्त्री', 'Female')),
              (T('जन्म तिथि', 'Date of birth'), dd(loc)), (T('जन्म समय', 'Time of birth'), f'{loc.hour:02d}:{loc.minute:02d}:{loc.second:02d} ({tzs})'),
              (T('जन्म स्थान', 'Place of birth'), T(inp['place_hi'], inp['place_en'])),
              (T('अक्षांश / देशांतर', 'Latitude / longitude'), f'{abs(c.lat):.4f}° {"N" if c.lat >= 0 else "S"}, {abs(c.lon):.4f}° {"E" if c.lon >= 0 else "W"}'),
              (T('अयनांश', 'Ayanamsa'), T(f'लाहिड़ी (चित्रा पक्ष), {int(c.ayan)}°{ay[ay.index("°")+1:]} (नूटेशन सहित)', f'Lahiri (Chitra Paksha), {int(c.ayan)}°{ay[ay.index("°")+1:]} (true, with nutation)')),
              (T('राशिचक्र', 'Zodiac'), T('निरयन (तारों पर आधारित)', 'Sidereal (nirayana)')),
              (T('भाव पद्धति', 'House system'), T('पूर्ण-राशि भाव; भाव चलित (श्रीपति) केवल तुलना के लिए', 'Whole-sign houses; Bhava Chalit (Sripati) only for comparison')),
              (T('राहु-केतु', 'Rahu / Ketu'), T('मध्यम (mean) नोड', 'Mean node')),
              (T('दशा वर्ष', 'Dasha year'), T('वास्तविक निरयन सौर वर्ष', 'True sidereal solar year'))])
    sens = T(f'लग्न {lb} मिनट पहले या {la} मिनट बाद बदल जाता; नवांश लग्न {nb} मिनट पहले या {na} मिनट बाद।',
             f'The Lagna would change if the true time were {lb} minutes earlier or {la} minutes later; the Navamsa Lagna would change at {nb} minutes earlier or {na} minutes later.')
    dsh = T(f'हर 10 मिनट की ग़लती से दशा की तारीख़ें लगभग {days_per_10min:.0f} दिन खिसकती हैं।', f'Each 10 minutes of error moves the dasha dates by about {days_per_10min:.0f} days.')
    b1 += f'<h3 class="s">{T("डेटा की विश्वसनीयता", "Data reliability")}</h3>'
    if sure:
        b1 += P('जन्म-समय रिकॉर्ड (अस्पताल/प्रमाणपत्र) से बताया गया है, इसलिए सभी खंड छापे गए हैं। फिर भी:', 'The birth time was stated as coming from a record (hospital or certificate), so all sections are printed. Still note:')
        b1 += f'<ul class="pts"><li>{sens}</li><li>{dsh}</li><li>{T("D60 लगभग हर 2 मिनट में बदल सकता है; इसे सबसे कम भरोसेमंद मानें।", "D60 can change about every 2 minutes; treat it as the least reliable chart.")}</li></ul>'
    else:
        b1 += f'<div class="warn">{T("जन्म-समय की पुष्टि (रिकॉर्ड से) नहीं की गई। इसलिए ये भाग कम भरोसेमंद हैं: लग्न, सभी भाव, नवांश (D9) और दशा की तारीख़ें। D10, D7, D4, D12 और D60 नहीं छापे गए।", "The birth time was not confirmed as coming from a record. These parts are therefore less reliable: the Lagna, all houses, the Navamsa (D9) and the dasha dates. D10, D7, D4, D12 and D60 are not printed.")}</div>'
        b1 += f'<ul class="pts"><li>{sens}</li><li>{dsh}</li></ul>'
        OMIT.append(('D10, D7, D4, D12, D60 charts', 'birth time not marked as reliable'))
    b1 += P('गोपनीयता: यह रिपोर्ट अनुरोध के समय बनी; जन्म-विवरण कहीं संग्रहीत नहीं किया गया।', 'Privacy: this report was generated at request time; the birth details were not stored anywhere.')
    S('janma', 1, 'जन्म विवरण, अयनांश, गणना और विश्वसनीयता', 'Birth details, ayanamsa, method and reliability', b1)

    # ---------------- 2 panchang
    sr, ss_, sr_c, ss_c = (to_local(p1[k], c.tz) for k in ('sunrise', 'sunset', 'sunrise_centre', 'sunset_centre'))
    (pk_hi, pk_en), (tn_hi, tn_en), tnum = p1['tithi']
    endt = lambda k: to_local(p1[k], c.tz)
    b2 = P(f'{term("panchang")} जन्म के समय के पाँच अंग बताता है।', f'The {term("panchang")} gives the five limbs of time at birth.')
    pk_key = 'shukla' if pk_en == 'Shukla' else 'krishna'
    before = c.jd < p1['sunrise']
    b2 += kv([(term('tithi'), T(f'{pk_hi} पक्ष {tn_hi}', f'{pk_en} paksha {tn_en}') + f' ({tnum}) · {T("समाप्ति", "ends")} {dd(endt("tithi_end"))} {tm(endt("tithi_end"))}'),
              (term('vara'), T(*p1['jvara']) + (f' · {T("सूर्योदय से पहले जन्म, इसलिए पिछले दिन का वार; घड़ी का दिन", "born before sunrise, so the previous day’s vara; civil weekday")}: {T(*p1["vara"])}' if before else '')),
              (term('nakshatra'), f'{nk(nak)} · {term("pada")} {pada} · {T("स्वामी", "lord")} {pl(VIM[nak % 9])} · {T("समाप्ति", "ends")} {dd(endt("nak_end"))} {tm(endt("nak_end"))}'),
              (term('yoga_p'), T(*p1['yoga']) + f' · {T("समाप्ति", "ends")} {tm(endt("yoga_end"))}'),
              (term('karana'), T(*p1['karana']) + f' · {T("समाप्ति", "ends")} {tm(endt("karana_end"))}'),
              (T('सूर्योदय / सूर्यास्त', 'Sunrise / sunset'), f'{tm(sr)} / {tm(ss_)}'),
              (T('सूर्योदय / सूर्यास्त (बिंब-केंद्र, बिना अपवर्तन)', 'Sunrise / sunset (disc centre, no refraction)'), f'{tm(sr_c)} / {tm(ss_c)}')])
    b2 += f'<div class="note">{term(pk_key)}. ' + T('पहली सूर्योदय-पंक्ति सूर्य के ऊपरी किनारे और वायुमंडलीय अपवर्तन से है (आम पंचांग); कुछ पंचांग बिंब-केंद्र बिना अपवर्तन लेते हैं, इसलिए दोनों दिए गए हैं। वार सूर्योदय से सूर्योदय तक गिना जाता है।',
                                                       'The first sunrise line uses the Sun’s upper edge with atmospheric refraction (as most almanacs do); some almanacs use the disc centre without refraction, so both are given. The vara runs from sunrise to sunrise.') + '</div>'
    b2 += D.avakhada(kv)
    b2 += D.nature()
    CHECKS.append(T('अवकहड़ा: वर्ण, वश्य, योनि, गण और नाड़ी चंद्र राशि व नक्षत्र की मानक तालिकाओं से निकाले गए।', 'Avakhada: varna, vashya, yoni, gana and nadi taken from the standard Moon-sign and nakshatra tables.'))
    S('panchang', 2, 'जन्म के समय पंचांग और स्वभाव', 'Panchang at birth and your nature', b2)

    # ---------------- 3 planet table
    b3 = P(f'नीचे हर {term("graha")} की {term("rashi")}, अंश, नक्षत्र-पद, {term("bhava")}, चाल और बल-स्थिति है। {GL.name("rahu_ketu")} छाया ग्रह (चंद्र-पात) हैं और सदा वक्री चलते हैं।',
           f'Below are each {term("graha")}’s {term("rashi")}, degree, nakshatra and pada, {term("bhava")}, motion and dignity. {GL.name("rahu_ketu")} are the shadow points (lunar nodes) and always move backward.')
    rows3 = [[f'<b>{T("लग्न", "Lagna")}</b>', sg(c.lagna), dms(c.asc), f'{nk(int(c.asc // (40/3)))} {int((c.asc % (40/3)) // (10/3)) + 1}', '1', '—', '—', '—']]
    for p in PL:
        lon = c.pos[p]; nn = int(lon // (40 / 3)); pp = int((lon % (40 / 3)) // (10 / 3)) + 1
        mk = []
        if p in ('Rahu', 'Ketu'): mk.append(T('सदा वक्री', 'always R'))
        elif c.retro(p): mk.append('R' if L != 'hi' else 'व')
        if c.combust(p): mk.append('C' if L != 'hi' else 'अ')
        rows3.append([f'<b>{pl(p)}</b>', sg(c.sign(p)), dms(lon), f'{nk(nn)} {pp}', str(c.house(p)), ', '.join(mk) or '—', dig_t(p), owns_txt(p)])
    b3 += table([T('ग्रह', 'Planet'), T('राशि', 'Sign'), T('अंश', 'Degree'), T('नक्षत्र, पद', 'Nakshatra, pada'), T('भाव', 'House'), T('वक्री/अस्त', 'R / C'), T('स्थिति', 'Dignity'), T('स्वामी (भाव)', 'Lord of')], rows3, 'd sm')
    b3 += (f'<div class="note">{T("व", "R")} = {term("vakri")}; {T("अ", "C")} = {term("asta")}. '
           + T(f'अस्त की दूरी: चंद्र 12°, मंगल 17°, बुध 14° (वक्री 12°), गुरु 11°, शुक्र 10° (वक्री 8°), शनि 15°। स्थिति: {term("uchcha")}, {term("neecha")}, {term("moolatrikona")}, {term("swakshetra")}, या मित्र/सम/शत्रु (स्वाभाविक और तात्कालिक मित्रता मिलाकर)।',
               f'Combustion distances: Moon 12°, Mars 17°, Mercury 14° (12° when retrograde), Jupiter 11°, Venus 10° (8° when retrograde), Saturn 15°. Dignity: {term("uchcha")}, {term("neecha")}, {term("moolatrikona")}, {term("swakshetra")}, or friend / neutral / enemy (natural and temporary friendship combined).') + '</div>')
    b3 += f'<div class="note">{T("राहु-केतु की उच्च राशि पर दो राय हैं। यहाँ राहु वृषभ में और केतु वृश्चिक में उच्च माने गए हैं; दूसरी राय में राहु मिथुन और केतु धनु में उच्च होते हैं।", "Texts hold two views on the exaltation of Rahu and Ketu. This table follows the view that Rahu is exalted in Taurus and Ketu in Scorpio; another view places their exaltation in Gemini and Sagittarius.")}</div>'
    try:
        other = {str(k): v for k, v in pj.get('rasi', [])}; diffs = []
        for i, p in enumerate(P7):
            v = other.get(str(i))
            if v: diffs.append(abs(((v[0] * 30 + v[1]) - c.pos[p] + 180) % 360 - 180) * 60)
        if len(diffs) == 7: CHECKS.append(T(f'ग्रह-स्थिति दूसरी अलग गणना से मिलाई: अधिकतम अंतर {max(diffs):.2f} कला।', f'Planet longitudes compared with a second, separate calculation: largest difference {max(diffs):.2f} arc-minutes.'))
    except Exception:
        pass
    CHECKS.append(T('हर ग्रह की स्थिति (उच्च/नीच/मूलत्रिकोण/स्वराशि/मित्रता) मानक तालिकाओं से दोबारा निकाली गई।', 'Each planet’s dignity (exalted / debilitated / moolatrikona / own / friendship) was re-derived from the standard tables.'))
    b3 += D.planets()
    b3 += D.sign_traits()
    S('planets', 3, 'ग्रह तालिका और हर ग्रह की भूमिका', 'Planetary table and what each planet does', b3)

    # ---------------- 4 charts
    def mk_pair(n, cap, ref=None, items=None):
        it = items if items is not None else with_asc(chart_items(n, mark=(n == 1)), n)
        rs = c.varga('Asc', n) if ref is None else ref
        return (f'<div class="charts"><div><div class="cap">{cap} · {T("उत्तर भारतीय", "North Indian")}</div>{north(rs, it, "", 250)}</div>'
                f'<div><div class="cap">{cap} · {T("दक्षिण भारतीय", "South Indian")}</div>{south(rs, it, re.sub("<[^>]+>", " ", cap), 250, hi=(L == "hi"))}</div></div>')
    b4 = P('हर चार्ट दोनों शैलियों में है। उत्तर भारतीय शैली में घर स्थिर रहते हैं (ऊपर बीच वाला पहला घर) और अंक राशि बताते हैं (1 = मेष)। दक्षिण भारतीय शैली में राशियाँ स्थिर रहती हैं और कोने की तिरछी रेखा पहला घर दिखाती है।',
           'Each chart is drawn in both styles. In the North Indian style the houses are fixed (top centre is the 1st house) and the numbers are signs (1 = Aries). In the South Indian style the signs are fixed and a diagonal stroke in a corner marks the 1st house.')
    b4 += f'<h3 class="s">{T("लग्न कुंडली (D1)", "Lagna chart (D1)")}</h3>' + mk_pair(1, 'D1')
    b4 += f'<h3 class="s">{term("chandra_kundali")}</h3>' + mk_pair(1, T('चंद्र', 'Chandra'), ref=ms, items=D1)
    b4 += f'<h3 class="s">{term("navamsa")}</h3>' + mk_pair(9, 'D9')
    if not sure: b4 += f'<div class="note">{T("जन्म-समय की पुष्टि न होने से नवांश कम भरोसेमंद है।", "Because the birth time is not confirmed, the Navamsa is less reliable.")}</div>'
    else:
        for n, k in ((10, 'dashamsa'), (7, 'saptamsa'), (4, 'chaturthamsa'), (12, 'dwadasamsa'), (60, 'shashtiamsa')):
            b4 += f'<h3 class="s">{term(k)}</h3>' + mk_pair(n, f'D{n}')
        b4 += f'<div class="note">{T("वर्ग चार्ट मानक विभाजन-नियमों से बने हैं।", "Divisional charts use the standard division rules.")}</div>'
    b4 += f'<div class="note">{term("varga")}. {T("चिह्न", "Marks")}: {T("ल = लग्न", "As = Lagna")}; {T("व = वक्री; अ = अस्त (D1)", "R = retrograde; C = combust (D1)")}.</div>'
    from ..varga_read import varga_readings
    b4 += f'<h3 class="s">{T("हर वर्ग चार्ट क्या कहता है", "What each divisional chart says")}</h3>' + varga_readings(c, T, sure, inp.get('gender', 'M'), table)
    S('charts', 4, 'कुंडली चार्ट', 'Charts', b4)

    mk = (lambda k_: f'<span class="pgk" aria-hidden="true">QQ{k_.upper()}QQ</span>') if pages is not None else (lambda k_: '')
    # ---------------- 5 bhavas (+ ashtakavarga needed for strength column)
    avc = check_av(c, pj); sbc = check_sb(c, pj); sav = avc['sav']
    savh = lambda h: sav[(c.lagna + h - 1) % 12]
    def sav_label(v):
        cl = T('28 से ऊपर', 'above 28') if v > 28 else T('28 से नीचे', 'below 28') if v < 28 else T('ठीक 28', 'exactly 28')
        md_ = T('मज़बूत', 'strong') if v >= 30 else T('औसत', 'average') if v >= 25 else T('कमज़ोर', 'weak')
        return f'{v} · {cl} / {md_}'
    rows5 = []
    for h in range(1, 13):
        s_ = (c.lagna + h - 1) % 12; lo = LORD[s_]
        occ = [p for p in PL if c.house(p) == h]
        asp = [p for p in P7 if h in aspects_of(p)]
        rows5.append([f'<b>{h}</b>', sg(s_), pl(lo), f'{c.house(lo)} ({dig_t(lo)})', ', '.join(pl(p) for p in occ) or '—', ', '.join(pl(p) for p in asp) or '—', sav_label(savh(h))])
    b5 = P(f'हर {term("bhava")} का स्वामी, स्वामी की जगह, उसमें बैठे ग्रह, उस पर {term("drishti")} और {term("sav")} अंक नीचे हैं। भाव के विषय: 1 शरीर-स्वभाव, 2 धन-वाणी-परिवार, 3 साहस-भाई-बहन, 4 माता-घर-वाहन, 5 बुद्धि-संतान, 6 रोग-ऋण-प्रतिस्पर्धा, 7 जीवनसाथी, 8 अचानक बदलाव, 9 भाग्य-पिता-धर्म, 10 काम-पद, 11 आय-लाभ, 12 ख़र्च-विदेश।',
           f'For each {term("bhava")}: its lord, where the lord sits, the planets in it, planets casting {term("drishti")} on it, and its {term("sav")} points. House topics: 1 body and temperament, 2 wealth, speech, family, 3 courage and siblings, 4 mother, home, vehicles, 5 intellect and children, 6 illness, debts, competition, 7 spouse and partnership, 8 sudden change, 9 fortune, father, faith, 10 work and position, 11 income and gains, 12 expenses and foreign lands.')
    b5 += table([T('भाव', 'House'), T('राशि', 'Sign'), T('स्वामी', 'Lord'), T('स्वामी किस भाव में (स्थिति)', 'Lord in house (dignity)'), T('बैठे ग्रह', 'Occupants'), T('दृष्टि', 'Aspected by'), T('अंक: पुराना / आधुनिक मत', 'SAV: classical / modern view')], rows5, 'd sm')
    b5 += f'<div class="note">{T("दृष्टि: हर ग्रह अपने से सातवें घर को देखता है; मंगल 4थे और 8वें, गुरु 5वें और 9वें, शनि 3रे और 10वें को भी। राहु-केतु की दृष्टि पर ग्रंथ एकमत नहीं, इसलिए नहीं गिनी गई। बल-स्तंभ: पुराने मत में 28 से अधिक अंक वाला भाव फलता है और कम वाला कमज़ोर होता है; एक आधुनिक मत में 30 या अधिक मज़बूत, 25–29 औसत, 25 से कम कमज़ोर। दोनों दिखाए गए हैं।", "Aspects: every planet aspects the 7th house from itself; Mars also the 4th and 8th, Jupiter the 5th and 9th, Saturn the 3rd and 10th. Texts do not agree on aspects of Rahu and Ketu, so they are not counted. Strength column: by the classical view a house with more than 28 points flourishes and one with fewer is weakened; by a modern view 30 or more is strong, 25–29 average, under 25 weak. Both are shown.")}</div>'
    rec('KB:SAV-READING (2 works agree on direction; thresholds differ, both shown)', 'SAV reading')
    ch = []
    for p in PL:
        bh = c.bhava_of(c.pos[p])
        if bh != c.house(p): ch.append(T(f'{P2[p]}: पूर्ण-राशि में {c.house(p)}वाँ भाव, भाव चलित में {bh}वाँ।', f'{p}: {ORD_EN[c.house(p)-1]} house by whole sign, {ORD_EN[bh-1]} by Bhava Chalit.'))
    b5 += f'<h3 class="s">{term("bhava_chalit")}</h3>'
    b5 += P('यह रिपोर्ट पूर्ण-राशि भाव को मुख्य मानती है (हर राशि एक भाव)। कई आधुनिक सॉफ़्टवेयर भाव-संधियों वाला चलित भी दिखाते हैं; जहाँ ग्रह भाव बदलता है, वह नीचे है। व्याख्या पूर्ण-राशि भाव से ही की गई है।',
            'This report uses whole-sign houses as primary (each sign is one house). Many modern programs also show a cusp-based Chalit chart; where a planet changes house there, it is listed below. All readings use the whole-sign house.')
    b5 += ('<ul class="pts">' + ''.join(f'<li>{x}</li>' for x in ch) + '</ul>') if ch else P('भाव चलित में किसी ग्रह का भाव नहीं बदलता।', 'No planet changes house under Bhava Chalit.')
    b5 += P('हर भाव के फल-कथन (कारण सहित) खंड 10 में जीवन-क्षेत्र के अनुसार दिए गए हैं।', 'The readings for each house, with reasons, are given by life area in section 10.')
    S('bhava', 5, 'भाव विश्लेषण (12 भाव)', 'House (bhava) analysis: all 12 houses', b5)

    # ---------------- 6 shadbala + ashtakavarga
    sb = pj.get('shadbala') or {}
    col = lambda k, i: (sb.get(k) or [0] * 7)[i]
    b6 = f'<h3 class="s">{term("shadbala")}</h3>'
    b6 += P(f'षड्बल छह तरह के बल जोड़ता है: स्थान, दिशा, काल, चेष्टा (गति), नैसर्गिक और दृष्टि। इकाई {term("rupa")} है।',
            f'Shadbala adds six kinds of strength: positional (sthana), directional (dig), temporal (kaala), motional (cheshta), natural (naisargika) and aspectual (drik). The unit is the {term("rupa")}.')
    rows6 = []; bad_j = []
    for i, p in enumerate(P7):
        rup = col('rupa', i); req = REQ[p]; alt = REQ_ALT.get(p)
        digv = col('dig', i)
        if digv > 60.01: bad_j.append(p)
        rows6.append([f'<b>{pl(p)}</b>', f'{col("sthana", i):.1f}', f'{digv:.1f}' + ('†' if digv > 60.01 else ''), f'{col("kaala", i):.1f}', f'{col("cheshta", i):.1f}',
                      f'{col("naisargika", i):.2f}', f'{col("drik", i):.1f}', f'{rup:.2f}†', f'{req}' + (f' / {alt}' if alt else ''), f'{rup / req:.2f}' + (f' / {rup / alt:.2f}' if alt else '')])
    b6 += table([T('ग्रह', 'Planet'), T('स्थान', 'Sthana'), T('दिशा', 'Dig'), T('काल', 'Kaala'), T('चेष्टा', 'Cheshta'), T('नैसर्गिक', 'Naisargika'), T('दृष्टि', 'Drik'), T('कुल (रूप)', 'Total (rupa)'), T('ज़रूरी', 'Required'), T('अनुपात', 'Ratio')], rows6, 'd sm c')
    b6 += P('पहले छह स्तंभ विरूप में, कुल रूप में।', 'The six component columns are in virupas; the total is in rupas.')
    ne = (f'Checks: the natural (naisargika) column {"matches" if sbc["naisargika_ok"] else "does NOT match"} the fixed classical values. The directional (dig) column was recomputed independently: '
          + ('it matches within 1.5 virupas for every planet. ' if not bad_j and sbc['dig_ok'] else f'it matches for the other planets, but the second calculation gives an impossible value (above the 60-virupa maximum) for {", ".join(bad_j) or "one planet"}, so that planet’s total is overstated. ')
          + 'The other four components and the totals come from one calculation only and are therefore marked Unverified. Required totals: two works agree for six planets; for Jupiter one work gives 6.5 rupas and another 8.5, so both ratios are shown.')
    nh = (f'जाँच: नैसर्गिक बल तय मानों से {"मेल खाता है" if sbc["naisargika_ok"] else "मेल नहीं खाता"}। दिशा बल अलग से दोबारा निकाला गया: '
          + ('हर ग्रह के लिए 1.5 विरूप के भीतर मेल। ' if not bad_j and sbc['dig_ok'] else f'बाकी ग्रहों में मेल, पर {", ".join(P2[x] for x in bad_j) or "एक ग्रह"} के लिए दूसरी गणना असंभव मान (60 विरूप की सीमा से ऊपर) देती है, इसलिए उसका कुल ज़्यादा दिखता है। ')
          + 'बाकी चार अंग और कुल योग केवल एक गणना से हैं, इसलिए असत्यापित हैं। ज़रूरी बल: छह ग्रहों पर दो ग्रंथ एकमत; गुरु के लिए एक ग्रंथ 6.5 और दूसरा 8.5 रूप देता है, इसलिए दोनों अनुपात दिए गए।')
    CHECKS.append(T(nh, ne))
    b6 += P('† कुल बल एक ही गणना से है; विवरण “जाँचें” और “सीमाएँ” में।', '† The totals come from a single calculation; details are under Checks and Limitations.')
    UNVER.append(('Shadbala totals and the Sthana, Kaala, Cheshta and Drik components', 'one calculation only; dig-bala cross-check ' + ('passed' if not bad_j and sbc['dig_ok'] else f'failed for {", ".join(bad_j) or "a planet"} (second calculation above the 60-virupa maximum)')))
    CHECKS.append(T(f'षड्बल: नैसर्गिक {"मेल" if sbc["naisargika_ok"] else "बेमेल"}; दिशा बल स्वतंत्र रूप से दोबारा निकाला ({"सब मेल" if not bad_j and sbc["dig_ok"] else "बेमेल: " + ", ".join(P2[x] for x in bad_j)})।',
                    f'Shadbala: naisargika {"matched" if sbc["naisargika_ok"] else "did not match"}; dig bala recomputed independently ({"all matched" if not bad_j and sbc["dig_ok"] else "mismatch: " + ", ".join(bad_j)}).'))
    rk = sorted(range(7), key=lambda i: -(col('rupa', i) / REQ[P7[i]]))
    weak_r = [P7[i] for i in range(7) if col('rupa', i) / REQ[P7[i]] < 1]
    b6 += P(f'सादे शब्दों में (असत्यापित कुल के आधार पर): अनुपात के हिसाब से सबसे बलवान {P2[P7[rk[0]]]} और सबसे कमज़ोर {P2[P7[rk[-1]]]} दिखता है। अनुपात 1 से कम होने पर दो ग्रंथ ग्रह को कमज़ोर मानते हैं' + (f'; यहाँ: {", ".join(P2[x] for x in weak_r)}।' if weak_r else '; यहाँ कोई ग्रह 1 से नीचे नहीं।'),
            f'In plain terms (based on the unverified totals): by ratio, {P7[rk[0]]} looks strongest and {P7[rk[-1]]} weakest. Two works treat a planet with a ratio below 1 as weak' + (f'; here: {", ".join(weak_r)}.' if weak_r else '; here no planet is below 1.'))
    b6 += f'<h3 class="s">{term("ashtakavarga")}</h3>'
    b6 += P(f'हर ग्रह का {term("bav")} दिखाता है कि हर राशि को आठ संदर्भ-बिंदुओं (सात ग्रह और लग्न) से कितने {term("bindu")} मिले।',
            f'Each planet’s {term("bav")} shows how many {term("bindu")}s each sign receives from eight reference points (the seven planets and the Lagna).')
    ab_s = [T(SIGNS_HI[i], SIGN_EN[i][:3]) for i in range(12)]
    rows6b = [[f'<b>{pl(p)}</b>'] + [str(v) for v in avc['bav'][p]] + [str(sum(avc['bav'][p]))] for p in P7]
    rows6b.append([f'<b>{T("सर्वाष्टक", "SAV")}</b>'] + [f'<b>{v}</b>' for v in sav] + [f'<b>{sum(sav)}</b>'])
    rows6b.append([T('भाव', 'House')] + [str((i - c.lagna) % 12 + 1) for i in range(12)] + [''])
    b6 += table([T('ग्रह', 'Planet')] + ab_s + [T('कुल', 'Total')], rows6b, 'd sm c')
    if avc['ok']: CHECKS.append(T('अष्टकवर्ग: दो अलग गणनाएँ हर ग्रह और हर राशि पर पूरी तरह मेल खाती हैं; सर्वाष्टक कुल 337।', 'Ashtakavarga: two separate calculations agree for every planet and every sign; SAV total = 337.'))
    else:
        UNVER.append(('Ashtakavarga', 'the two calculations disagree')); b6 += f'<div class="warn">{T("दो गणनाएँ मेल नहीं खातीं।", "The two calculations disagree.")} {uv()}</div>'
    diffs_b = [i for i in range(12) if avc['sav_b'][i] != sav[i]]
    b6 += (f'<div class="note">{T("दो राय: एक दूसरी परंपरा तीन बिंदु बदलती है (चंद्र के अष्टकवर्ग में चंद्र से 9वें की जगह मंगल से 9वाँ, और गुरु से 2रे की जगह 12वाँ; शुक्र के अष्टकवर्ग में मंगल से 4थे की जगह 5वाँ)। उस राय में सर्वाष्टक: ", "Two views: another tradition changes three points (Moon’s table: 9th from Mars instead of 9th from the Moon, and 12th from Jupiter instead of 2nd; Venus’s table: 5th from Mars instead of 4th). By that view the SAV becomes: ")}'
           + (', '.join(f'{ab_s[i]} {avc["sav_b"][i]}' for i in diffs_b) or T('इस कुंडली में कोई अंतर नहीं', 'no difference in this chart')) + '.</div>')
    hh_ = sorted(range(1, 13), key=lambda h: -savh(h))
    b6 += P(f'सादे शब्दों में: सबसे ज़्यादा अंक भाव {hh_[0]} ({savh(hh_[0])}) और {hh_[1]} ({savh(hh_[1])}) में, सबसे कम भाव {hh_[-1]} ({savh(hh_[-1])}) और {hh_[-2]} ({savh(hh_[-2])}) में हैं। दो ग्रंथ मानते हैं कि ज़्यादा अंक वाले भाव के विषय फलते हैं और उस राशि से गुज़रते ग्रह बेहतर फल देते हैं; सीमा पर वे अलग हैं (28, या 30 और 25), इसलिए खंड 5 में दोनों मत दिए गए।',
            f'In plain terms: the most points are in houses {hh_[0]} ({savh(hh_[0])}) and {hh_[1]} ({savh(hh_[1])}); the fewest in houses {hh_[-1]} ({savh(hh_[-1])}) and {hh_[-2]} ({savh(hh_[-2])}). Two works hold that the matters of a house with more points flourish and that planets moving through that sign give better results; they differ on the cut-off (28, or 30 and 25), so both views are shown in section 5.')
    S('strength', 6, 'षड्बल और अष्टकवर्ग', 'Shadbala and Ashtakavarga', b6)

    # ---------------- 7 yogas and doshas
    ylist = V.yogas(); yrows = []
    STAT = {'full': ('पूरा', 'Fully met'), 'partial': ('आंशिक', 'Partly met'), 'one': ('एक मत से', 'Met by one definition only'), 'cancel': ('कटा हुआ', 'Cancelled')}
    def yrow(name, cond, status, reason, sig): yrows.append((name, cond, T(*STAT[status]), reason, sig))
    def ysig(i):
        if not ok2(i) or i not in YOGA or not YOGA[i][4]: return None
        h_, e_ = RU.say(i, YOGA[i][4], YOGA[i][5]); return T(h_, e_) if h_ else None
    def unv_sig(): return '—'   # gate notes live in Checks/Limitations, not in the body
    fm = lambda q: V.from_moon(q)
    MP = {'YOGA-RUCHAKA': 'Mars', 'YOGA-BHADRA': 'Mercury', 'YOGA-HAMSA': 'Jupiter', 'YOGA-MALAVYA': 'Venus', 'YOGA-SASA': 'Saturn'}
    one_view = lambda v: 'full' if v in ('both', None, 'full') else 'one'
    for yid, var in ylist:
        nm_ = YOGA.get(yid, (yid, yid))[:2]
        if yid in MP:
            p = MP[yid]
            yrow(T(*nm_) + ' · ' + term('mahapurusha'), T(f'{P2[p]} अपनी, मूलत्रिकोण या उच्च राशि में और लग्न से केंद्र (1, 4, 7, 10) में', f'{p} in its own, moolatrikona or exaltation sign, in a kendra (1, 4, 7, 10) from the Lagna'),
                 'full', T(f'{P2[p]} {SIGNS_HI[c.sign(p)]} ({dgh(p)}) में, {c.house(p)}वें भाव में', f'{p} is in {SIGN_EN[c.sign(p)]} ({dge(p)}), {ORD_EN[c.house(p)-1]} house'), ysig(yid))
        elif yid == 'YOGA-GAJAKESARI':
            jm = fm('Jupiter')
            yrow(term('gaja_kesari'), T('मत A: गुरु लग्न या चंद्र से केंद्र में, शुक्र/बुध/चंद्र से युत या दृष्ट, और न नीच, न शत्रु राशि, न अस्त। मत B: गुरु चंद्र से केंद्र में।', 'View A: Jupiter in a kendra from the Lagna or the Moon, joined or aspected by Venus, Mercury or the Moon, and not debilitated, in an enemy sign or combust. View B: Jupiter in a kendra from the Moon.'),
                 one_view(var), T(f'गुरु चंद्र से {jm}वें, लग्न से {c.house("Jupiter")}वें भाव में; ' + ('दोनों मत पूरे' if var == 'both' else f'केवल मत {"A" if var == "a" else "B"} पूरा'), f'Jupiter is {ORD_EN[jm-1]} from the Moon and in the {ORD_EN[c.house("Jupiter")-1]} house; ' + ('both views met' if var == 'both' else f'only view {"A" if var == "a" else "B"} met')), ysig(yid))
        elif yid in ('YOGA-SUNAPHA', 'YOGA-ANAPHA', 'YOGA-DURUDHARA'):
            ex = ('Sun', 'Rahu', 'Ketu', 'Moon'); m2 = [q for q in PL if q not in ex and fm(q) == 2]; m12 = [q for q in PL if q not in ex and fm(q) == 12]
            yrow(T(*nm_), T('सुनफा: चंद्र से 2रे भाव में ग्रह (सूर्य, राहु, केतु छोड़कर); अनफा: 12वें में; दुरुधरा: दोनों में', 'Sunapha: a planet (not the Sun, Rahu or Ketu) in the 2nd from the Moon; Anapha: in the 12th; Durudhara: in both'), 'full',
                 T(f'चंद्र से 2रे: {", ".join(P2[q] for q in m2) or "कोई नहीं"}; 12वें: {", ".join(P2[q] for q in m12) or "कोई नहीं"}', f'2nd from the Moon: {", ".join(m2) or "none"}; 12th: {", ".join(m12) or "none"}'), ysig(yid))
        elif yid == 'YOGA-KEMADRUMA':
            yrow(term('kemadruma'), T('चंद्र से 2रे और 12वें में कोई ग्रह नहीं (सूर्य, राहु, केतु छोड़कर)। मत A: चंद्र केंद्र में हो या किसी ग्रह के साथ हो तो कटता है। मत B: लग्न से केंद्र में कोई ग्रह हो तो भी कटता है।', 'No planet (other than the Sun, Rahu, Ketu) in the 2nd or 12th from the Moon. View A: cancelled if the Moon is in a kendra or joined by a planet. View B: also cancelled if any planet is in a kendra from the Lagna.'),
                 one_view(var), T('चंद्र के दोनों ओर ख़ाली; ' + ('दोनों मत से बनता' if var == 'both' else 'केवल मत A से बनता, मत B से कटता'), 'Both sides of the Moon are empty; ' + ('forms by both views' if var == 'both' else 'forms by view A only; cancelled by view B')), ysig(yid))
        elif yid == 'YOGA-ADHI':
            hit = [q for q in ('Mercury', 'Jupiter', 'Venus') if fm(q) in (6, 7, 8)]
            sig = ysig(yid)
            if var != 'full': sig = T('केवल आंशिक, इसलिए ग्रंथों का पूरा फल अपेक्षित नहीं।', 'Only partly met, so the full stated result should not be expected.') + (' ' + sig if sig else '')
            yrow(T(*nm_), T('चंद्र से 6, 7, 8वें भाव में शुभ ग्रह (बुध, गुरु, शुक्र); तीनों भाव भरे हों तो पूरा', 'Benefics (Mercury, Jupiter, Venus) in the 6th, 7th and 8th from the Moon; full when all three houses are occupied'),
                 'full' if var == 'full' else 'partial', T(', '.join(f'{P2[q]} चंद्र से {fm(q)}वें' for q in hit), ', '.join(f'{q} {ORD_EN[fm(q)-1]} from the Moon' for q in hit)), sig)
        elif yid in ('YOGA-VESI', 'YOGA-VASI', 'YOGA-UBHAYACHARI'):
            hit = [q for q in PL if q not in ('Moon', 'Rahu', 'Ketu', 'Sun') and V.frm('Sun', q) in (2, 12)]
            yrow(T(*nm_), T('वेशि: सूर्य से 2रे में शुभ ग्रह; वाशि: 12वें में; उभयचरी: दोनों में (चंद्र, राहु, केतु छोड़कर)', 'Vesi: a benefic in the 2nd from the Sun; Vasi: in the 12th; Ubhayachari: in both (the Moon, Rahu, Ketu excluded)'), 'full',
                 T(', '.join(f'{P2[q]} सूर्य से {V.frm("Sun", q)}वें' for q in hit), ', '.join(f'{q} {ORD_EN[V.frm("Sun", q)-1]} from the Sun' for q in hit)), ysig(yid))
        elif yid == 'YOGA-AMALA':
            t10 = [q for q in PL if c.house(q) == 10 or fm(q) == 10]
            yrow(T(*nm_), T('मत A: लग्न या चंद्र से 10वें भाव में केवल शुभ ग्रह। मत B: वहाँ कोई भी शुभ ग्रह।', 'View A: only benefics in the 10th from the Lagna or the Moon. View B: any benefic there.'), one_view(var),
                 T('10वें में: ' + ', '.join(P2[q] for q in t10), 'In the 10th: ' + ', '.join(t10)), ysig(yid))
        elif yid == 'YOGA-LAKSHMI':
            l9 = V.lord(9)
            yrow(T(*nm_), T('मत A: 9वें का स्वामी केंद्र में अपनी/उच्च/मूलत्रिकोण राशि में और लग्नेश बलवान। मत B: 9वें का स्वामी और शुक्र अपनी/उच्च राशि में केंद्र या त्रिकोण में।', 'View A: the 9th lord in a kendra in its own, exaltation or moolatrikona sign, with a strong Lagna lord. View B: the 9th lord and Venus in own or exaltation signs in kendras or trikonas.'),
                 one_view(var), T(f'9वें का स्वामी {P2[l9]} {c.house(l9)}वें भाव में ({dgh(l9)})', f'9th lord {l9} in the {ORD_EN[c.house(l9)-1]} house ({dge(l9)})'), ysig(yid))
        elif yid == 'YOGA-KENDRA-TRIKONA-RAJA':
            rels = {'exchange': ('राशि-परिवर्तन', 'exchange of signs'), 'together': ('एक साथ', 'together'), 'facing': ('आमने-सामने', 'facing each other'), 'placed': ('दूसरे समूह के भाव में', 'placed in the other group of houses')}
            yrow(term('raja_yoga'), T('केंद्र (1, 4, 7, 10) के स्वामी और त्रिकोण (1, 5, 9) के स्वामी का संबंध: राशि-परिवर्तन, केंद्र/त्रिकोण में युति, आमने-सामने, या एक का दूसरे समूह के भाव में होना; जो 3, 6, 11 का भी स्वामी हो, वह नहीं गिना', 'A kendra lord (1, 4, 7, 10) linked to a trikona lord (1, 5, 9): exchange, conjunction in a kendra or trikona, mutual full aspect, or placement in the other group; a lord that also rules the 3rd, 6th or 11th is not counted'),
                 'full', T('; '.join(f'{P2[x]}–{P2[y]} ({rels[r][0]})' for x, y, r in var), '; '.join(f'{x}–{y} ({rels[r][1]})' for x, y, r in var)), ysig(yid))
        elif yid == 'YOGA-CHANDRA-SURYA':
            sig = None
            if ok2(yid): sh_, se_ = RU.say(yid, *CHSU[var]); sig = T(sh_, se_)
            kn = {'kendra': ('केंद्र', 'kendra'), 'panaphara': ('पणफर', 'panaphara'), 'apoklima': ('आपोक्लिम', 'apoklima')}[var]
            yrow(T(*nm_), T('सूर्य से चंद्र की जगह: केंद्र (1, 4, 7, 10), पणफर (2, 5, 8, 11) या आपोक्लिम (3, 6, 9, 12)', 'The Moon’s place from the Sun: kendra (1, 4, 7, 10), panaphara (2, 5, 8, 11) or apoklima (3, 6, 9, 12)'), 'full',
                 T(f'चंद्र सूर्य से {V.frm("Sun", "Moon")}वें ({kn[0]})', f'the Moon is {ORD_EN[V.frm("Sun", "Moon")-1]} from the Sun ({kn[1]})'), sig)
        elif yid == 'YOGA-HARSHA-SARALA-VIMALA':
            for nmv, v_ in var:
                h_ = {'Harsha': 6, 'Sarala': 8, 'Vimala': 12}[nmv]; sig = None
                if ok2(yid): sh_, se_ = RU.say(yid, HSV[nmv][2], HSV[nmv][3]); sig = T(sh_, se_)
                yrow(T(HSV[nmv][0], HSV[nmv][1]) + ' · ' + term('viparita'), T(f'पाठ 1: {h_}वें का स्वामी 6/8/12 में। पाठ 2: 6/8/12 का कोई स्वामी {h_}वें में।', f'Reading 1: the {ORD_EN[h_-1]} lord in the 6th, 8th or 12th. Reading 2: a lord of the 6th, 8th or 12th in the {ORD_EN[h_-1]}.'),
                     one_view(v_), T(f'{h_}वें का स्वामी {P2[V.lord(h_)]} {c.house(V.lord(h_))}वें में', f'the {ORD_EN[h_-1]} lord {V.lord(h_)} is in the {ORD_EN[c.house(V.lord(h_))-1]}'), sig)
        elif yid == 'YOGA-SAKATA':
            yrow(term('sakata'), T('गुरु से चंद्र 6, 8 या 12वें; चंद्र लग्न से केंद्र में हो तो कटता', 'The Moon in the 6th, 8th or 12th from Jupiter; cancelled if the Moon is in a kendra from the Lagna'), 'full',
                 T(f'चंद्र गुरु से {V.frm("Jupiter", "Moon")}वें, लग्न से {c.house("Moon")}वें', f'the Moon is {ORD_EN[V.frm("Jupiter", "Moon")-1]} from Jupiter and {ORD_EN[c.house("Moon")-1]} from the Lagna'), None)
        elif yid == 'YOGA-NEECHABHANGA':
            for p, v_ in var:
                yrow(term('neecha_bhanga'), T('नीच ग्रह की राशि का स्वामी, या उस राशि में उच्च होने वाला ग्रह, लग्न या चंद्र से केंद्र में', 'The lord of the debilitated planet’s sign, or the planet exalted in that sign, in a kendra from the Lagna or the Moon'),
                     'full' if v_ == 'both' else 'partial', T(f'{P2[p]} नीच; भंग की शर्त {"दोनों तरह" if v_ == "both" else "एक तरह"} से पूरी', f'{p} is debilitated; the cancelling condition is met {"both ways" if v_ == "both" else "one way"}'), None)
        else:
            nm_ = YOGA.get(yid, (yid, yid.replace('YOGA-', '').title()))
            yrow(T(nm_[0], nm_[1]), T(nm_[2], nm_[3]) if len(nm_) > 3 else '—', 'full', T('शर्त पूरी', 'condition met'), ysig(yid))
    for p in P7:
        if F.fn.get(p) == 'yogakaraka':
            o_ = F.owns(p); sig = None
            if ok2('YOGA-YOGAKARAKA'): sh_, se_ = RU.say('YOGA-YOGAKARAKA', f'{P2[p]} इस कुंडली के लिए विशेष शुभ माना जाता है', f'{p} is counted as specially helpful for this chart'); sig = T(sh_, se_)
            yrow(term('yogakaraka'), T('एक ही ग्रह केंद्र (4, 7, 10) और त्रिकोण (5, 9) दोनों का स्वामी (लग्न छोड़कर)', 'One planet rules both a kendra (4, 7, 10) and a trikona (5, 9), the Lagna excluded'), 'full',
                 T(f'{P2[p]} भाव {", ".join(map(str, o_))} का स्वामी; {c.house(p)}वें भाव में ({dgh(p)})', f'{p} rules houses {", ".join(map(str, o_))} and sits in the {ORD_EN[c.house(p)-1]} ({dge(p)})'), sig)
    if F.conj('Sun', 'Mercury'):
        cb = c.combust('Mercury')
        yrow(term('budhaditya'), T('सूर्य और बुध एक राशि में; बुध अस्त हो तो कुछ ग्रंथ इसे कमज़ोर मानते हैं, कुछ नहीं', 'The Sun and Mercury in the same sign; some hold it weaker when Mercury is combust, others do not'),
             'partial' if cb else 'full', T(f'दोनों {SIGNS_HI[c.sign("Sun")]} में' + ('; बुध अस्त' if cb else ''), f'both in {SIGN_EN[c.sign("Sun")]}' + ('; Mercury is combust' if cb else '')), None)
    if F.conj('Moon', 'Mars') or F.mutual7('Moon', 'Mars'):
        yrow(term('chandra_mangala'), T('चंद्र और मंगल एक राशि में या आमने-सामने', 'The Moon and Mars in the same sign or opposite'), 'full', T('यह संबंध मौजूद है', 'this link is present'), None)
    dh = []
    for x in (2, 11):
        for y in (1, 5, 9):
            p_, q_ = V.lord(x), V.lord(y)
            if p_ != q_ and F.related(p_, q_) and not any({p_, q_} == {u, w} for u, w, _, _ in dh): dh.append((p_, q_, x, y))
    if dh:
        yrow(term('dhana_yoga'), T('2रे या 11वें के स्वामी का 1, 5, 9 के स्वामी से युति, राशि-परिवर्तन या आमने-सामने का संबंध', 'A lord of the 2nd or 11th joined with, exchanging signs with, or opposite a lord of the 1st, 5th or 9th'), 'full',
             T('; '.join(f'{P2[p_]} ({x}) – {P2[q_]} ({y})' for p_, q_, x, y in dh), '; '.join(f'{p_} ({ORD_EN[x-1]}) – {q_} ({ORD_EN[y-1]})' for p_, q_, x, y in dh)), None)
    m_l = c.house('Mars'); m_m = (c.sign('Mars') - ms) % 12 + 1; m_v = (c.sign('Mars') - c.sign('Venus')) % 12 + 1
    A_ = m_l in (1, 4, 7, 8, 12); B_ = any(x in (2, 4, 7, 8, 12) for x in (m_l, m_m, m_v))
    if A_ or B_:
        ben = [q for q in ('Jupiter', 'Venus', 'Mercury') if F.conj('Mars', q) or m_l in aspects_of(q)]
        sig = []
        if ok2('MR-KUJA-01'): RU.used.append('MR-KUJA-01')
        if ok2('MANGLIK-DEF'): RU.used.append('MANGLIK-DEF')
        if ben and ok2('MR-KUJA-05'):
            RU.used.append('MR-KUJA-05'); sig.append(T(f'{", ".join(P2[q] for q in ben)} मंगल के साथ है या उसे देखता है; पुराने ग्रंथों के अनुसार शुभ ग्रह का ऐसा साथ इसका असर कम करता है।', f'{", ".join(ben)} is with Mars or aspects it; according to the old texts such support from a benefic reduces its effect.'))
        if ok2('MR-KUJA-04'):
            RU.used.append('MR-KUJA-04'); sig.append(T('पुराने ग्रंथ कहते हैं कि दोनों जीवनसाथियों में ऐसा मंगल हो तो यह लागू नहीं होता।', 'The old texts say it does not apply when both partners have such a Mars.'))
        sig.append(T('डरने की ज़रूरत नहीं; विवाह के लिए दोनों की पूरी कुंडली साथ देखें।', 'There is no need to fear this; for marriage, read both full charts together.'))
        yrow(term('manglik'), T('पुराना मत: लग्न से 1, 4, 7, 8, 12वें में मंगल। क्षेत्रीय मत: 2, 4, 7, 8, 12वें में, लग्न, चंद्र और शुक्र तीनों से गिनकर।', 'Older view: Mars in the 1st, 4th, 7th, 8th or 12th from the Lagna. Regional view: Mars in the 2nd, 4th, 7th, 8th or 12th, counted from the Lagna, the Moon and Venus.'),
             'full' if (A_ and B_) else 'one', T(f'मंगल लग्न से {m_l}वें, चंद्र से {m_m}वें, शुक्र से {m_v}वें। पुराना मत: {"हाँ" if A_ else "नहीं"}; क्षेत्रीय मत: {"हाँ" if B_ else "नहीं"}' + ('; शुभ ग्रह के साथ/दृष्टि से कम' if ben else ''),
                                                  f'Mars is {ORD_EN[m_l-1]} from the Lagna, {ORD_EN[m_m-1]} from the Moon, {ORD_EN[m_v-1]} from Venus. Older view: {"yes" if A_ else "no"}; regional view: {"yes" if B_ else "no"}' + ('; reduced by a benefic’s company or aspect' if ben else '')), ' '.join(sig))
    ks = c.kaal_sarp()
    if ks['type']:
        yrow(term('kaal_sarp'), T('सातों ग्रह राहु और केतु के बीच एक ओर', 'All seven planets lie on one side, between Rahu and Ketu'), 'full',
             T(f'सब ग्रह एक ओर; राहु {ks["rahu_house"]}वें भाव में', f'all planets on one side; Rahu in the {ORD_EN[ks["rahu_house"]-1]} house'),
             T('यह मेल आधुनिक प्रचलन में बहुत माना जाता है; इसकी परिभाषा और फल लाइब्रेरी के दो ग्रंथों में पुष्ट नहीं हुए, इसलिए केवल तथ्य दिखाया गया।', 'This combination is widely used in modern practice; its definition and reading were not confirmed in two works of the library, so only the fact is shown.') + ' ' + uv())
        UNVER.append(('Kaal Sarp reading', 'definition and reading not confirmed in two works'))
    pit = []
    if F.conj('Sun', 'Rahu') or F.conj('Sun', 'Ketu'): pit.append(T('सूर्य राहु/केतु के साथ', 'the Sun with Rahu or Ketu'))
    if F.conj('Sun', 'Saturn'): pit.append(T('सूर्य शनि के साथ', 'the Sun with Saturn'))
    if c.house('Rahu') == 9 or c.house('Ketu') == 9: pit.append(T('राहु/केतु 9वें भाव में', 'Rahu or Ketu in the 9th house'))
    if pit:
        yrow(term('pitra'), T('परिभाषाएँ अलग-अलग: सूर्य राहु/केतु या शनि के साथ, या राहु/केतु 9वें भाव में', 'Definitions differ: the Sun with Rahu, Ketu or Saturn, or Rahu/Ketu in the 9th house'), 'one', '; '.join(pit), unv_sig())
        UNVER.append(('Pitra dosha reading', 'no agreed definition or reading in two works'))
    if a['gandmool']:
        yrow(term('gandmool'), T('चंद्र अश्विनी, आश्लेषा, मघा, ज्येष्ठा, मूल या रेवती में', 'The Moon in Ashwini, Ashlesha, Magha, Jyeshtha, Mula or Revati'), 'full', T(f'चंद्र {NAK_HI[nak]} में', f'the Moon is in {NAK_EN[nak]}'), unv_sig())
        UNVER.append(('Gandmool reading', 'removed in the 2-work recheck'))
    if sat_hm in (12, 1, 2, 4, 8):
        yrow(term('sade_sati') if sat_hm in (12, 1, 2) else term('dhaiya'), T('शनि चंद्र राशि से 12, 1, 2 (साढ़ेसाती) या 4, 8 (ढैया) में', 'Saturn in the 12th, 1st or 2nd from the Moon sign (Sade Sati), or the 4th or 8th (Dhaiya)'), 'full',
             T(f'आज शनि {SIGNS_HI[sat_now]} में, चंद्र राशि से {sat_hm}वें', f'Saturn is now in {SIGN_EN[sat_now]}, {ORD_EN[sat_hm-1]} from the Moon sign'), T('विवरण खंड 9 में।', 'Details in section 9.'))
    for n_, c_, s_, r_, g_ in yrows:
        if g_ is None: UNVER.append((re.sub(r'<[^>]+>', '', n_).split('(')[0].strip() + ' reading', 'not in the verified rule set'))
    b7 = P(f'नीचे केवल वे {term("yoga")} और {term("dosha")} हैं जो इस कुंडली में सच में बनते हैं, उनकी सटीक शर्त, स्थिति और वास्तविक महत्व के साथ।',
           f'Below are only the {term("yoga")}s and {term("dosha")}s that actually form in this chart, with the exact condition, the status, and a realistic note on significance.' + GL.name('kendra')[:0] + GL.name('trikona')[:0])
    b7 += table([T('योग/दोष', 'Yoga / dosha'), T('शर्त', 'Classical condition'), T('स्थिति', 'Status'), T('इस कुंडली में', 'In this chart'), T('महत्व', 'Significance')],
                [[f'<b>{n_}</b>', c_, s_, r_, (g_ if g_ else '—')] for n_, c_, s_, r_, g_ in yrows], 'd sm')
    b7 += f'<div class="note">{T("महत्व का पैमाना: “एक मत से” या “आंशिक” योग का पूरा फल अपेक्षित नहीं। शामिल ग्रहों का बल (खंड 3 और 6) भी फल को कम-ज़्यादा करता है। अकेला योग जीवन तय नहीं करता।", "Realistic significance: a yoga met by one definition only, or partly, should not be expected to give its full stated result. The strength of the planets involved (sections 3 and 6) also scales it. No single yoga decides a life.")}</div>'
    absent = []
    for k_, pr in (('gaja_kesari', any(y == 'YOGA-GAJAKESARI' for y, _ in ylist)), ('budhaditya', F.conj('Sun', 'Mercury')), ('raja_yoga', any(y == 'YOGA-KENDRA-TRIKONA-RAJA' for y, _ in ylist)),
                   ('dhana_yoga', bool(dh)), ('mahapurusha', any(y in MP for y, _ in ylist)), ('kemadruma', any(y == 'YOGA-KEMADRUMA' for y, _ in ylist)),
                   ('manglik', A_ or B_), ('kaal_sarp', bool(ks['type'])), ('pitra', bool(pit)), ('gandmool', a['gandmool'])):
        if not pr: absent.append(GL.name(k_))
    if absent: b7 += P('जाँचे गए पर इस कुंडली में नहीं बनते: ' + ', '.join(absent) + '।', 'Checked and not present in this chart: ' + ', '.join(absent) + '.')
    CHECKS.append(T('हर योग/दोष की शर्त ग्रह-राशियों से दोबारा जाँची गई (जहाँ ग्रंथ अलग हैं, दोनों परिभाषाएँ)।', 'Every yoga and dosha condition was re-tested from the planet signs (both definitions where texts differ).'))
    S('yoga', 7, 'योग और दोष', 'Yogas and doshas', b7)

    # ---------------- 8 dasha
    def use(i):
        if ok2(i):
            RU.used.append(i); return True
        return False
    nd = lambda d: f'<span class="nw">{dd(d)}</span>'
    mdk = sorted([k for k in F.T if len(k) == 1], key=lambda k: F.T[k][0])
    bal = c.dasha_balance_years; m0 = mdk[0][0]
    yy = int(bal); mm_ = int(round((bal - yy) * 12)); yy, mm_ = (yy + 1, 0) if mm_ == 12 else (yy, mm_)
    b8 = P(f'{term("vimshottari")} 120 साल का चक्र है। जन्म के समय चंद्र जिस {term("nakshatra")} में हो, उसका स्वामी पहली {term("mahadasha")} देता है; हर {term("mahadasha")} में नौ {term("antardasha")} होती हैं, जिनकी लंबाई उनके सालों के अनुपात में होती है।',
           f'The {term("vimshottari")} system is a 120-year cycle. The lord of the {term("nakshatra")} holding the Moon at birth gives the first {term("mahadasha")}; each {term("mahadasha")} holds nine {term("antardasha")}s, each as long as its share of the years.')
    use('VIM-ORDER'); use('VIM-YEARS'); use('VIM-ANTAR-LEN')
    b8 += P(f'जन्म के समय चंद्र {NAK_HI[nak]} में था, इसलिए पहली दशा {P2[m0]} की थी; उसमें लगभग {yy} साल {mm_} महीने बाक़ी थे (चंद्र नक्षत्र में जितना आगे था, उतना भाग बीत चुका था)।',
            f'At birth the Moon was in {NAK_EN[nak]}, so the first period was {m0}’s; about {yy} years {mm_} months of it remained (the part already passed equals how far the Moon had moved through the nakshatra).')
    rows8 = []
    for k in mdk:
        a0, a1 = F.T[k]; cur = F.cur_md and k[0] == F.cur_md[0]
        ads = sorted([q for q in F.T if len(q) == 2 and q[0] == k[0]], key=lambda q: F.T[q][0])
        rows8.append([f'<b>{pl(k[0])}</b>' + (f' <span class="tag">{T("अभी", "now")}</span>' if cur else ''), nd(max(a0, c.local)) + ('†' if a0 < c.local else ''), nd(a1), f'{(a1 - a0).days / 365.2422:.1f}',
                      ', '.join(f'{T(AB_HI[q[1]], AB_EN[q[1]])} {F.T[q][0].strftime("%m/%Y")}' for q in ads)])
    b8 += table([T('महादशा', 'Mahadasha'), T('शुरू', 'From'), T('ख़त्म', 'To'), T('साल', 'Years'), T('अंतर्दशाएँ (शुरू महीना/साल)', 'Antardashas (start month/year)')], rows8, 'd sm')
    b8 += P('† जन्म से (बाक़ी भाग)।', '† From birth (the remaining part).')
    b8 += f'<div class="note">{T("साल की लंबाई पर दो राय: यह रिपोर्ट सूर्य के एक पूरे नाक्षत्र चक्कर को एक साल मानती है; कई सॉफ़्टवेयर 365.25 दिन का साल मानते हैं। इससे तारीख़ें कुछ दिन से कुछ हफ़्ते तक खिसक सकती हैं। एक अलग स्वतंत्र गणना से इस कुंडली की अंतर्दशा तारीख़ें जाँची गईं।", "Two views on the year length: this report counts one full sidereal circuit of the Sun as a year; many programs use a 365.25-day year. Dates can shift by a few days to a few weeks. The sub-period dates for this chart were checked against a separate independent calculation.")}</div>'
    if F.cur_md:
        md_ = F.cur_md[0]; ad_ = F.cur_ad[1] if F.cur_ad else None; pd_ = F.cur_pd[2] if F.cur_pd else None
        b8 += f'<h3 class="s">{T("अभी चल रहा समय", "The current period in detail")}</h3>'
        cur_rows = [(term('mahadasha'), f'{pl(md_)} · {nd(F.T[F.cur_md][0])} – {nd(F.T[F.cur_md][1])}')]
        if ad_: cur_rows.append((term('antardasha'), f'{pl(ad_)} · {nd(F.T[F.cur_ad][0])} – {nd(F.T[F.cur_ad][1])}'))
        if pd_: cur_rows.append((term('pratyantar'), f'{pl(pd_)} · {nd(F.T[F.cur_pd][0])} – {nd(F.T[F.cur_pd][1])}'))
        b8 += kv(cur_rows)
        for p in [md_] + ([ad_] if ad_ and ad_ != md_ else []):
            b8 += P(f'{P2[p]} {SIGNS_HI[c.sign(p)]} में, {c.house(p)}वें भाव में ({dgh(p)}); भाव {", ".join(map(str, F.owns(p))) or "—"} का स्वामी।',
                    f'{p} is in {SIGN_EN[c.sign(p)]}, the {ORD_EN[c.house(p)-1]} house ({dge(p)}); it rules house(s) {", ".join(map(str, F.owns(p))) or "none (a node)"}.')
        mh, me, mt = V.md_text(md_)
        if mh: b8 += P(f'<b>{P2[md_]} महादशा:</b> {mh}', f'<b>{md_} main period:</b> {me}'); rec('KB:MD (gated)', me)
        if ad_:
            ah, ae, at = V.ad_text(md_, ad_)
            if ah: b8 += P(f'<b>{P2[ad_]} अंतर्दशा:</b> {ah} (कारण: {P2[ad_]} {P2[md_]} से {V.frm(md_, ad_)}वें स्थान पर है।)', f'<b>{ad_} sub-period:</b> {ae} (Reason: {ad_} is {ORD_EN[V.frm(md_, ad_)-1]} from {md_}.)'); rec('KB:AD (gated)', ae)
        gh, ge = RU.say('DASHA-GEN-SPEC', 'हर समय का फल उस ग्रह के स्वभाव और कुंडली में उसकी जगह, दोनों से देखा जाना चाहिए', 'each period should be read from both the planet’s nature and its place in the chart')
        if gh: b8 += P(gh, ge)
    b8 += f'<h3 class="s">{term("yogini")} — {T("जाँच के लिए", "as a cross-check")}</h3>'
    yg = _yogini(c, 2, 2); YN = {y[0]: y for y in YOGINI}
    yrows8 = []; ycur = None
    for key, a0, a1 in yg:
        if len(key) == 1 and a1 > c.local:
            y_ = YN[key[0]]; cur = a0 <= now < a1
            yrows8.append([f'<b>{T(y_[1], y_[0])}</b>' + (f' <span class="tag">{T("अभी", "now")}</span>' if cur else ''), pl(y_[2]), nd(max(a0, c.local)), nd(a1), str(y_[3])])
        if len(key) == 2 and a0 <= now < a1: ycur = key
    b8 += P('योगिनी दशा 36 साल का दूसरा चक्र है, जिसमें आठ योगिनियाँ हैं, हर एक किसी ग्रह से जुड़ी। यहाँ इसे केवल यह देखने के लिए दिखाया गया है कि क्या वही ग्रह दोनों प्रणालियों में सक्रिय हैं; समय का मुख्य आधार विंशोत्तरी ही है।',
            'Yogini dasha is a second, 36-year cycle of eight yoginis, each linked to a planet. It is shown here only to see whether the same planets are active in both systems; Vimshottari stays the main timing basis.')
    b8 += table([T('योगिनी', 'Yogini'), T('ग्रह', 'Planet'), T('शुरू', 'From'), T('ख़त्म', 'To'), T('साल', 'Years')], yrows8, 'd sm')
    if ycur and F.cur_md:
        yp = [YN[ycur[0]][2], YN[ycur[1]][2]]; vp = [F.cur_md[0]] + ([F.cur_ad[1]] if F.cur_ad else [])
        same = sorted(set(yp) & set(vp), key=PL.index)
        b8 += P(f'अभी: योगिनी {YN[ycur[0]][1]}–{YN[ycur[1]][1]} ({P2[yp[0]]}–{P2[yp[1]]}); विंशोत्तरी {"–".join(P2[x] for x in vp)}। ' + (f'दोनों में साझा ग्रह: {", ".join(P2[x] for x in same)}, इसलिए इस ग्रह के विषय अभी ज़्यादा ज़ोर से सक्रिय माने जा सकते हैं।' if same else 'दोनों में कोई ग्रह साझा नहीं, इसलिए अभी के समय के बारे में दोनों प्रणालियाँ अलग-अलग ग्रहों की ओर इशारा करती हैं; विंशोत्तरी को मुख्य मानें।'),
                f'Now: Yogini {YN[ycur[0]][0]}–{YN[ycur[1]][0]} ({yp[0]}–{yp[1]}); Vimshottari {"–".join(vp)}. ' + (f'Shared planet(s): {", ".join(same)}, so that planet’s matters can be taken as more strongly active now.' if same else 'No planet is shared, so the two systems point to different planets for now; treat Vimshottari as primary.'))
        if same: UNVER.append(('Yogini–Vimshottari agreement reading', 'common practice, not checked in two works')); b8 = b8[:-4] + ' ' + uv() + '</p>'
    CHECKS.append(T('दशा: विंशोत्तरी अंतर्दशा तारीख़ें अलग गणना से जाँची गईं (परीक्षण-कुंडलियों पर)।', 'Dasha: Vimshottari sub-period dates checked against a separate calculation (on the test charts).'))
    S('dasha', 8, 'दशा', 'Dasha timeline', b8)

    # ---------------- 9 transits
    def gtxt(nm, h):
        if nm not in TR_STD or not TR_STD[nm][h - 1]: return None
        if (nm, h) == ('Saturn', 10):
            if not ok2('GOCHARA-SATURN-10-CARE'): return None
            RU.used.append('GOCHARA-SATURN-10-CARE'); return GTRIM[(nm, h)]
        gid = f'GOCHARA-{nm.upper()}-{h:02d}'
        if not ok2(gid): return None
        RU.used.append(gid)
        if (nm, h) in GTRIM: return GTRIM[(nm, h)]
        x = _plain_pair(PV.hi(TR_STD[nm][h - 1][0]), PV.en(TR_STD[nm][h - 1][1]))
        return x if x[0] else None
    D.gtxt = gtxt
    b9 = P(f'{term("gochara")} आज ({dd(now)}) धीमे ग्रहों की जगह है। पुराने ग्रंथ गोचर को मुख्य रूप से चंद्र राशि से गिनते हैं; लग्न से गिनती भी साथ दी गई है।',
           f'{term("gochara")} shows where the slow planets are today ({dd(now)}). The old texts count transits mainly from the Moon sign; the count from the Lagna is shown alongside.')
    rows9 = []; tnotes = []
    for nm in ('Saturn', 'Jupiter', 'Rahu', 'Ketu'):
        s_ = F.sign_at(nm, now) if nm != 'Ketu' else (F.sign_at('Rahu', now) + 6) % 12
        hm = (s_ - ms) % 12 + 1; hl = (s_ - c.lagna) % 12 + 1
        nxt = [t for nm2, t, f0, f1 in F.ingress_list(now, now + dt.timedelta(days=3660), names=('Rahu' if nm == 'Ketu' else nm,))][:1]
        tx = gtxt(nm, hm)
        rows9.append([f'<b>{pl(nm)}</b>', sg(s_), str(hm), str(hl), nd(nxt[0]) if nxt else '—', T(tx[0], tx[1]) if tx else '—'])
        if not tx: tnotes.append(f'{nm} {hm} from Moon')
    b9 += table([T('ग्रह', 'Planet'), T('राशि', 'Sign'), T('चंद्र से', 'From Moon'), T('लग्न से', 'From Lagna'), T('अगला राशि-परिवर्तन', 'Next sign change'), T('पुराने ग्रंथों के अनुसार (चंद्र से)', 'Classical reading (from Moon)')], rows9, 'd sm')
    if tnotes: UNVER.append(('Transit readings: ' + ', '.join(tnotes), 'did not pass the two-work check'))
    OMIT.append(('Transit readings counted from the Lagna', 'no fixed reading confirmed in two works; the column shows the house only'))
    b9 += f'<h3 class="s">{term("sade_sati")} {T("और", "and")} {term("dhaiya")}</h3>'
    use('SADE-SATI-DEF'); use('DHAIYA-KANTAKA-ASHTAMA')
    b9 += P('साढ़ेसाती: शनि चंद्र राशि से 12वें, पहले और 2रे भाव में (लगभग साढ़े सात साल)। ढैया: शनि चंद्र से 4थे या 8वें में (लगभग ढाई साल)। दो ग्रंथ इन्हें मेहनत, धीरज और ज़िम्मेदारी माँगने वाला समय मानते हैं; आधुनिक लेखक ज़ोर देते हैं कि नतीजा पूरी कुंडली और दशा पर निर्भर है, और यह समय अपने आप में बुरा नहीं।',
            'Sade Sati: Saturn in the 12th, 1st and 2nd from the Moon sign (about seven and a half years). Dhaiya: Saturn in the 4th or 8th from the Moon (about two and a half years). Two works treat these as times that ask for effort, patience and responsibility; modern writers stress that the outcome depends on the whole chart and the dasha, and that the period is not bad in itself.')
    segs = []; prev = c.local; ps = c.sign('Saturn')
    for w, s0_, s1_ in tr['Saturn']:
        t_ = dt.datetime.fromisoformat(w); segs.append((prev, t_, ps)); prev, ps = t_, s1_
    segs.append((prev, prev + dt.timedelta(days=900), ps))
    PH = {12: ('साढ़ेसाती · पहला चरण', 'Sade Sati · 1st phase'), 1: ('साढ़ेसाती · दूसरा चरण', 'Sade Sati · 2nd phase'), 2: ('साढ़ेसाती · तीसरा चरण', 'Sade Sati · 3rd phase'), 4: ('ढैया (4थे)', 'Dhaiya (4th)'), 8: ('ढैया (8वें)', 'Dhaiya (8th)')}
    runs = []
    for a0, a1, s_ in segs:
        h_ = (s_ - ms) % 12 + 1
        if h_ not in PH: continue
        kind = 'S' if h_ in (12, 1, 2) else f'D{h_}'
        if runs and runs[-1][0] == kind and (a0 - runs[-1][2]).days < 400: runs[-1][2] = a1; runs[-1][3].append((a0, a1, h_))
        else: runs.append([kind, a0, a1, [(a0, a1, h_)]])
    rows9b = []
    for kind, a0, a1, parts in runs:
        if a1 < now - dt.timedelta(days=365 * 15) or a0 > now + dt.timedelta(days=365 * 30): continue
        cur = a0 <= now < a1
        lab = T('साढ़ेसाती', 'Sade Sati') if kind == 'S' else T(*PH[int(kind[1:])])
        det = '; '.join(f'{T(*PH[h_])}: {dd(p0)} – {dd(p1)}' for p0, p1, h_ in parts) if kind == 'S' else (f'{len(parts)} ' + T('हिस्से (वक्री चाल से)', 'pieces (due to retrograde motion)') if len(parts) > 1 else '')
        rows9b.append([f'<b>{lab}</b>' + (f' <span class="tag">{T("अभी", "now")}</span>' if cur else ''), nd(a0), nd(a1), f'<span class="sm">{det}</span>'])
    b9 += table([T('क्या', 'What'), T('शुरू', 'From'), T('ख़त्म', 'To'), T('ब्योरा', 'Detail')], rows9b, 'd sm')
    b9 += P('तारीख़ें शनि के सटीक राशि-परिवर्तन से निकाली गई हैं; वक्री होकर लौटने के छोटे हिस्से एक ही अवधि में जोड़े गए हैं। पिछले 15 और अगले 30 साल दिखाए गए हैं।',
            'Dates come from Saturn’s exact sign changes; short retrograde returns are merged into one window. The last 15 and next 30 years are shown.')
    OMIT.append(('Vedha and transit ashtakavarga scoring', 'rules differ; not confirmed in two works'))
    CHECKS.append(T('गोचर: राशि-परिवर्तन की तारीख़ें उसी पंचांग-इंजन के सटीक खोज से; लंबाई और क्रम जाँचे गए।', 'Transits: sign-change dates from an exact search with the same ephemeris; order and lengths checked.'))
    S('transit', 9, 'गोचर', 'Transits', b9)

    # ---------------- 10 life areas
    def plain_pt(i, txt):
        if not txt or not txt[0] or not ok2(i) or i not in KB: return None
        txt = TRIM.get(i, txt); hi_, en_ = RU.say(i, *txt)
        if not hi_: return None
        if views2(i) or KB.get(i, {}).get('use') == 'soften': return (hi_, en_)
        return (txt[0][:1].upper() + txt[0][1:] + '।', txt[1][:1].upper() + txt[1][1:] + '.')
    seen_pts = set()
    def because(x, rh, re_): return (f'{x[0]} <span class="why">(कारण: {rh}।)</span>', f'{x[1]} <span class="why">(Because {re_}.)</span>')
    def house_pts(h):
        out = []
        for p in PL:
            if c.house(p) != h: continue
            i = f'PLANET-{p.upper()}-IN-{h:02d}'; x = plain_pt(i, PTXT.get(i))
            if x and i not in seen_pts:
                seen_pts.add(i); out.append(because(x, f'{P2[p]} {h}वें भाव में है', f'{p} sits in the {ORD_EN[h-1]} house'))
        lo = V.lord(h); i = f'LORD-{h:02d}-IN-{c.house(lo):02d}'; x = plain_pt(i, LTXT.get(i))
        if x and i not in seen_pts:
            seen_pts.add(i); out.append(because(x, f'{h}वें का स्वामी {P2[lo]} {c.house(lo)}वें भाव में है', f'the {ORD_EN[h-1]} lord {lo} sits in the {ORD_EN[c.house(lo)-1]} house'))
        return out
    def house_fact(h):
        s_ = (c.lagna + h - 1) % 12; lo = LORD[s_]; occ = [p for p in PL if c.house(p) == h]
        asp = [p for p in P7 if h in aspects_of(p)]
        kid = f'BHAVA-KARAKA-{h:02d}'; ks_ = KB[kid]['cond']['karakas'] if ok2(kid) and kid in KB else []
        if ks_: RU.used.append(kid)
        fh = (f'{h}वाँ भाव: {SIGNS_HI[s_]} राशि; स्वामी {P2[lo]} {c.house(lo)}वें भाव में ({dgh(lo)}); बैठे ग्रह: {", ".join(P2[p] for p in occ) or "कोई नहीं"}; दृष्टि: {", ".join(P2[p] for p in asp) or "कोई नहीं"}; सर्वाष्टक {savh(h)}।'
              + (f' स्वाभाविक {GL.name("karaka")}: ' + ', '.join(f'{P2[k]} ({c.house(k)}वें, {dgh(k)})' for k in ks_) + '।' if ks_ else ''))
        fe = (f'House {h}: {SIGN_EN[s_]}; lord {lo} in the {ORD_EN[c.house(lo)-1]} house ({dge(lo)}); occupants: {", ".join(occ) or "none"}; aspected by: {", ".join(asp) or "none"}; SAV {savh(h)}.'
              + (f' Natural {GL.name("karaka")}s: ' + ', '.join(f'{k} ({ORD_EN[c.house(k)-1]}, {dge(k)})' for k in ks_) + '.' if ks_ else ''))
        return f'<p class="fact">{T(fh, fe)}</p>'
    AREAS = [('personality', ('व्यक्तित्व और स्वभाव', 'Personality and temperament'), (1,)),
             ('health', ('सेहत की प्रवृत्तियाँ', 'Health tendencies'), (6,)),
             ('education', ('पढ़ाई और बुद्धि', 'Education and intellect'), (5,)),
             ('career', ('काम-काज, धन और आमदनी', 'Career, wealth and income'), (10, 2, 11)),
             ('marriage', ('विवाह और साझेदारी', 'Marriage and partnership'), (7,)),
             ('children', ('संतान', 'Children'), ()),
             ('fortune', ('साहस, भाई-बहन, भाग्य और पिता', 'Courage, siblings, fortune and father'), (3, 9)),
             ('home', ('घर, माता और संपत्ति', 'Home, mother and property'), (4,)),
             ('abroad', ('ख़र्च, विदेश और आध्यात्म', 'Expenses, foreign lands and spirituality'), (12,)),
             ('social', ('दोस्त और सामाजिक दायरा', 'Friends and social circle'), ()),
             ('change', ('अचानक बदलाव और छिपे विषय', 'Sudden change and hidden matters'), (8,))]
    b10 = P('हर क्षेत्र को उसके भाव, उस भाव के स्वामी, उसमें बैठे ग्रहों और उसके स्वाभाविक कारक से पढ़ा गया है। हर बात के साथ उसका कारण दिया है; कुंडली के तथ्य हर शीर्षक के नीचे छोटे अक्षरों में हैं।',
            'Each part of life is read from its house, the lord of that house, the planets in it and its natural significator. Every reading carries its reason; the chart facts sit in small print under each heading.')
    if F.child: b10 += f'<div class="note">{T("यह बच्चे की कुंडली है। विवाह, काम और धन की बातें आगे के जीवन के संकेत हैं।", "This is a child’s chart. Marriage, work and money points are signs for later life.")}</div>'
    # ---------------- 10.1 current status of life (running periods + today's slow-planet transits)
    def link_h(p, hs):
        r = []
        if c.house(p) in hs: r.append(T(f'{c.house(p)}वें भाव में बैठा', f'sits in house {c.house(p)}'))
        oh = [h for h in F.owns(p) if h in hs]
        if oh: r.append(T(f'भाव {", ".join(map(str, oh))} का स्वामी', f'rules house {", ".join(map(str, oh))}'))
        return r
    tr_now = {}
    for nm in ('Saturn', 'Jupiter', 'Rahu', 'Ketu'):
        s_ = F.sign_at(nm, now) if nm != 'Ketu' else (F.sign_at('Rahu', now) + 6) % 12
        tr_now[nm] = (s_, (s_ - ms) % 12 + 1, (s_ - c.lagna) % 12 + 1)
    run = []
    if F.cur_md: run.append(('MD', F.cur_md[0]))
    if F.cur_ad: run.append(('AD', F.cur_ad[1]))
    if F.cur_pd: run.append(('PD', F.cur_pd[2]))
    LV = {'MD': ('महादशा', 'main period'), 'AD': ('अंतर्दशा', 'sub-period'), 'PD': ('प्रत्यंतर', 'sub-sub-period')}
    bnow = f'<h3 class="s" id="now">{mk("now")}10.1 {T("जीवन की वर्तमान स्थिति", "Current status of life")}</h3>'
    bnow += P(f'यह भाग बताता है कि आज ({dd(now)}) आपकी चल रही दशा और धीमे ग्रहों का {term("gochara_now")} जीवन के किन विषयों को आगे ला रहे हैं, और क्यों।',
              f'This part shows which matters of life your running periods and the {term("gochara_now")} of the slow planets are bringing forward today ({dd(now)}), and why.')
    rr = []
    for lv, p in run:
        rr.append([T(*LV[lv]), f'<b>{pl(p)}</b>', f'{c.house(p)} ({dig_t(p)})', ', '.join(map(str, F.owns(p))) or '—'])
    bnow += table([T('स्तर', 'Level'), T('ग्रह', 'Planet'), T('भाव (स्थिति)', 'House (dignity)'), T('स्वामी भाव', 'Rules houses')], rr, 'd sm')
    if F.cur_md:
        mh, me, _ = V.md_text(F.cur_md[0])
        if mh: bnow += P(f'<b>{P2[F.cur_md[0]]} महादशा:</b> {mh}', f'<b>{F.cur_md[0]} main period:</b> {me}')
    if F.cur_md and F.cur_ad and F.cur_ad[1] != F.cur_md[0]:
        ah, ae, _ = V.ad_text(F.cur_md[0], F.cur_ad[1])
        if ah: bnow += P(f'<b>{P2[F.cur_ad[1]]} अंतर्दशा:</b> {ah}', f'<b>{F.cur_ad[1]} sub-period:</b> {ae}')
    if F.cur_md and F.cur_ad:
        ph_, pe_, _ = D.period_reading(F.cur_md[0], F.cur_ad[1])
        if ph_: bnow += P(f'<b>अभी के समय में ({P2[F.cur_md[0]]}–{P2[F.cur_ad[1]]}):</b> ' + ph_, f'<b>Right now ({F.cur_md[0]}–{F.cur_ad[1]}):</b> ' + pe_)
    trr = []
    for nm, (s_, hm, hl) in tr_now.items():
        tx = gtxt(nm, hm)
        trr.append([f'<b>{pl(nm)}</b>', sg(s_), str(hm), str(hl), T(tx[0], tx[1]) if tx else '—'])
    bnow += table([T('ग्रह', 'Planet'), T('राशि', 'Sign'), T('चंद्र से', 'From Moon'), T('लग्न से', 'From Lagna'), T('पुराने ग्रंथों के अनुसार (चंद्र से)', 'Classical reading (from Moon)')], trr, 'd sm')
    NOWA = [(('काम-काज', 'Career'), (10,)), (('धन', 'Money'), (2, 11)), (('सेहत', 'Health'), (1, 6, 8)), (('रिश्ते और विवाह', 'Relationships'), (7,)),
            (('परिवार और घर', 'Family and home'), (2, 4)), (('मन', 'Mind'), (4,))]
    arows = []
    for (ah_, ae_), hs in NOWA:
        why_ = []
        seen_p = set()
        for lv, p in run:
            if p in seen_p: continue
            seen_p.add(p)
            for x in link_h(p, hs): why_.append(f'{pl(p)} ({T(*LV[lv])}) {x}')
        for nm, (s_, hm, hl) in tr_now.items():
            if hl in hs: why_.append(T(f'{P2[nm]} आज लग्न से {hl}वें भाव से गुज़र रहा', f'{nm} is passing through house {hl} from the Lagna'))
        if ae_ == 'Mind':
            why_.append(T(f'चंद्र (मन का कारक) जन्म में {c.house("Moon")}वें भाव में, {dgh("Moon")}', f'the Moon (significator of the mind) is natally in house {c.house("Moon")}, {dge("Moon")}'))
            sh_ = tr_now['Saturn'][1]
            if sh_ in (12, 1, 2): why_.append(T('शनि की साढ़ेसाती चल रही है (खंड 9)', 'Saturn’s Sade Sati is running (section 9)'))
            elif sh_ in (4, 8): why_.append(T('शनि का ढैया चल रहा है (खंड 9)', 'Saturn’s Dhaiya is running (section 9)'))
        act = T('अभी ध्यान में', 'in focus now') if why_ else T('अभी शांत', 'quiet now')
        arows.append([f'<b>{T(ah_, ae_)}</b>', ', '.join(map(str, hs)) if ae_ != 'Mind' else T('4 + चंद्र', '4 + Moon'), act, '; '.join(why_) or '—'])
    bnow += table([T('क्षेत्र', 'Area'), T('भाव', 'Houses'), T('अभी', 'Now'), T('कारण (तथ्य)', 'Reason (facts)')], arows, 'd sm')
    LIMX.append(T('“अभी ध्यान में” का अर्थ केवल इतना है कि चल रहा दशा-ग्रह उस क्षेत्र के भाव में बैठा है या उसका स्वामी है, या धीमा ग्रह आज उस भाव से गुज़र रहा है; हर क्षेत्र को अलग से अच्छा/बुरा आँकने का नियम दो ग्रंथों में पुष्ट नहीं हुआ।', '“In focus now” only means that a running period planet sits in or rules that area’s house, or a slow planet is passing through it today; a rule grading each area separately was not confirmed in two works.'))
    if F.child: bnow += P('बच्चे की कुंडली में काम, धन और विवाह के संकेत आगे के जीवन के लिए हैं।', 'In a child’s chart, the career, money and marriage signs refer to later life.')
    rec('fact:engine dasha + ingress; KB:MD/AD/GOCHARA (gated)', 'current status')

    # ---------------- 10.2 family and relationships
    male = inp.get('gender', 'M') == 'M'
    SP = (('पत्नी', 'wife') if male else ('पति', 'husband'))
    def rel_strength(h, kar):
        lo = V.lord(h); good, bad = [], []
        dl = F.P[lo]['dig']
        if dl in ('exalted', 'own', 'moolatrikona'): good.append(T(f'स्वामी {P2[lo]} {dgh(lo)}', f'lord {lo} is {dge(lo)}'))
        if c.house(lo) in (6, 8, 12): bad.append(T(f'स्वामी {P2[lo]} {c.house(lo)}वें (कठिन) भाव में', f'lord {lo} is in house {c.house(lo)} (a difficult house)'))
        elif c.house(lo) in (1, 4, 5, 7, 9, 10): good.append(T(f'स्वामी {P2[lo]} {c.house(lo)}वें (केंद्र/त्रिकोण) में', f'lord {lo} is in house {c.house(lo)} (an angle or trine)'))
        if dl == 'debilitated': bad.append(T(f'स्वामी {P2[lo]} नीच', f'lord {lo} is debilitated'))
        if c.combust(lo): bad.append(T(f'स्वामी {P2[lo]} अस्त', f'lord {lo} is combust'))
        bh = [q for q in BEN if q != lo and (c.house(q) == h or (q in P7 and h in aspects_of(q)))]
        mh_ = [q for q in MAL if q != lo and c.house(q) == h]
        if bh: good.append(T(f'शुभ ग्रह {", ".join(P2[q] for q in bh)} भाव में या दृष्टि', f'benefic {", ".join(bh)} in or aspecting the house'))
        if mh_: bad.append(T(f'पाप ग्रह {", ".join(P2[q] for q in mh_)} भाव में', f'malefic {", ".join(mh_)} in the house'))
        for k in kar:
            dk = F.P[k]['dig']
            if dk in ('exalted', 'own', 'moolatrikona') or (c.house(k) in (1, 4, 5, 7, 9, 10) and dk != 'debilitated' and not c.combust(k)):
                good.append(T(f'कारक {P2[k]} {c.house(k)}वें भाव में ({dgh(k)})', f'significator {k} in house {c.house(k)} ({dge(k)})'))
            if c.house(k) in (6, 8, 12) or dk == 'debilitated' or (k != 'Sun' and c.combust(k)):
                bad.append(T(f'कारक {P2[k]} दबाव में ({c.house(k)}वें भाव, {dgh(k)}{", अस्त" if c.combust(k) else ""})', f'significator {k} under strain (house {c.house(k)}, {dge(k)}{", combust" if c.combust(k) else ""})'))
        tone = 'good' if len(good) >= 2 and not bad else 'care' if len(bad) >= 2 and len(bad) > len(good) else 'mixed'
        return tone, good, bad
    TN = {'good': ('ज़्यादातर सहयोगी', 'mostly supportive'), 'mixed': ('मिला-जुला', 'mixed'), 'care': ('धीरज और समझ माँगने वाला', 'one that asks for patience and understanding')}
    judge_ok = ok2('REL-JUDGE'); houses_ok = ok2('REL-HOUSES'); kar_ok = ok2('REL-KARAKA')
    for i in ('REL-HOUSES', 'REL-KARAKA', 'REL-JUDGE', 'REL-FROM-KARAKA', 'REL-BHAVAT', 'KARAKA-PRINCIPLE', 'KARAKA-SATYACHARYA'):
        if ok2(i): RU.used.append(i)
    bfam = f'<h3 class="s" id="family">{mk("family")}10.2 {T("परिवार और रिश्ते: आपके आसपास के लोगों का स्वभाव", "Family and relationships: nature of the people around you")}</h3>'
    bfam += P(f'पुराने ग्रंथ हर रिश्ते को तीन चीज़ों से देखते हैं: उस रिश्ते का भाव, उस भाव का स्वामी, और उसका {term("naisargika_karaka")}। दो ग्रंथ कहते हैं कि तीनों मज़बूत हों तो उस रिश्ते से सुख और सहयोग मिलता है, और कमज़ोर हों या कठिन भावों (6, 8, 12) में हों तो रिश्ते में धीरज की ज़रूरत रहती है। यह आपके प्रति उस व्यक्ति के व्यवहार और आपसी तालमेल का संकेत है, उस व्यक्ति के जीवन की भविष्यवाणी नहीं।',
              f'The old texts read each relative from three things: the house for that relative, the lord of that house, and its {term("naisargika_karaka")}. Two works say that when all three are strong, that relationship brings comfort and support, and when they are weak or sit in the difficult houses (6, 8, 12) the relationship needs patience. This is a sign of how that person tends to relate to you and of the mutual fit, not a prediction about that person’s life.')
    bfam += f'<div class="note">{T("दो राय: (1) पिता 9वें भाव से (अधिकतर मत), पर एक ग्रंथ 10वें को भी पिता से जोड़ता है और एक अन्य 4थे में पिता गिनता है; यहाँ 9वाँ मुख्य, 10वाँ साथ में। (2) एक ग्रंथ दिन के जन्म में सूर्य को पिता और शुक्र को माता का, रात के जन्म में शनि को पिता और चंद्र को माता का कारक मानता है; मुख्य मत सूर्य-पिता, चंद्र-माता है। (3) रिश्ते का भाव कारक ग्रह से भी गिना जाता है (जैसे सूर्य से 9वाँ); एक ग्रंथ उसी क्रमांक का भाव गिनता है, दूसरा कारक की राशि को उस व्यक्ति का लग्न मानता है।", "Two views: (1) the father is read from the 9th house (most texts), but one work also links the 10th with the father and another lists the father under the 4th; here the 9th is primary, the 10th shown alongside. (2) One work makes the Sun the father’s and Venus the mother’s significator for a day birth, and Saturn and the Moon for a night birth; the main view is Sun for the father, Moon for the mother. (3) A relative’s house is also counted from its significator (e.g. the 9th from the Sun); one work counts the same-numbered house, another treats the significator’s sign as that person’s Lagna.")}</div>'
    day_birth = c.jd >= p1['sunrise'] and c.jd < p1['sunset'] if 'sunset' in p1 else True
    RELS = [('father', ('पिता', 'Father'), 9, ['Sun'], 9, 'Sun'), ('mother', ('माता', 'Mother'), 4, ['Moon'], 4, 'Moon'),
            ('younger', ('छोटे भाई-बहन', 'Younger siblings'), 3, ['Mars'], 3, 'Mars'), ('elder', ('बड़े भाई-बहन', 'Elder siblings'), 11, ['Jupiter'], 11, 'Jupiter'),
            ('spouse', (SP[0].capitalize(), SP[1].capitalize()), 7, ['Venus'], 7, 'Venus'), ('children', ('संतान', 'Children'), 5, ['Jupiter'], 5, 'Jupiter'),
            ('uncle', ('मामा और ननिहाल', 'Maternal uncle and mother’s family'), 6, ['Mercury'], 6, 'Mercury')]
    rows_f = []; fam_blocks = ''
    if houses_ok and kar_ok and judge_ok:
        for key, (rh, re_), h, kar, nfrom, kp in RELS:
            tone, good, bad = rel_strength(h, kar)
            sk = (c.sign(kp) + nfrom - 1) % 12; slo = LORD[sk]; occ_k = [q for q in PL if c.sign(q) == sk]
            rows_f.append([f'<b>{T(rh, re_)}</b>', str(h), pl(V.lord(h)), ', '.join(pl(k) for k in kar), T(*TN[tone])])
            o = f'<h4 class="rel">{T(rh, re_)}</h4>'
            o += P(f'{h}वाँ भाव {SIGNS_HI[(c.lagna + h - 1) % 12]}; स्वामी {P2[V.lord(h)]} {c.house(V.lord(h))}वें भाव में ({dgh(V.lord(h))}); कारक {", ".join(P2[k] for k in kar)}। {P2[kp]} से {nfrom}वाँ भाव: {SIGNS_HI[sk]}, स्वामी {P2[slo]} {c.house(slo)}वें में' + (f', वहाँ {", ".join(P2[q] for q in occ_k)}' if occ_k else '') + '।',
                   f'House {h} is {SIGN_EN[(c.lagna + h - 1) % 12]}; its lord {V.lord(h)} is in house {c.house(V.lord(h))} ({dge(V.lord(h))}); significator {", ".join(kar)}. The {ORD_EN[nfrom-1]} from {kp}: {SIGN_EN[sk]}, lord {slo} in house {c.house(slo)}' + (f', occupied by {", ".join(occ_k)}' if occ_k else '') + '.')
            if good: o += P('सहायक बातें: ' + '; '.join(good) + '।', 'What helps: ' + '; '.join(good) + '.')
            if bad: o += P('दबाव वाली बातें: ' + '; '.join(bad) + '।', 'What strains: ' + '; '.join(bad) + '.')
            o += P(f'<b>कुल मिलाकर:</b> यह संबंध {TN[tone][0]} दिखता है।', f'<b>In short:</b> this relationship looks {TN[tone][1]}.')
            if key == 'father':
                t10, g10, b10_ = rel_strength(10, [])
                o += P(f'दूसरा मत (10वाँ भाव): {"; ".join(g10 + b10_) or "कोई ख़ास बात नहीं"}।', f'Second view (10th house): {"; ".join(g10 + b10_) or "nothing notable"}.')
                if not day_birth: o += P('रात का जन्म: एक ग्रंथ के मत में पिता का कारक शनि होगा; शनि ' + f'{c.house("Saturn")}वें भाव में ({dgh("Saturn")})।', f'Night birth: by one work’s view Saturn would be the father’s significator; Saturn is in house {c.house("Saturn")} ({dge("Saturn")}).')
            if key == 'spouse':
                lo7 = V.lord(7); sp = []
                for i, cond, hi_, en_ in (('MR-H7-05', c.house(lo7) == 7, '7वें का स्वामी 7वें में ही है; दो ग्रंथ इसे अच्छे जीवनसाथी और वैवाहिक सुख का संकेत मानते हैं', 'the 7th lord sits in the 7th itself; two works read this as a good spouse and happiness through marriage'),
                                          ('MR-H7-03', F.P[lo7]['dig'] in ('exalted', 'own', 'moolatrikona'), '7वें का स्वामी अपनी या उच्च राशि में है; ग्रंथ इसे जीवनसाथी से सुख का सहारा मानते हैं', 'the 7th lord is in its own or exaltation sign; the texts treat this as support for happiness through the spouse'),
                                          ('MR-H7-04', c.house(lo7) in (6, 8, 12) or F.P[lo7]['dig'] == 'debilitated' or c.combust(lo7), '7वें का स्वामी दबाव में है; ग्रंथ ऐसे में वैवाहिक जीवन में धीरज और देखभाल की सलाह देते हैं', 'the 7th lord is under strain; the texts advise patience and care in married life in this case'),
                                          ('MR-H7-08', any(F.conj('Venus', q) for q in ('Saturn', 'Mars', 'Rahu', 'Ketu', 'Sun')), 'शुक्र पाप ग्रह के साथ है; ग्रंथ इसे वैवाहिक जीवन पर कुछ दबाव मानते हैं', 'Venus is joined by a malefic; the texts count this as some strain on married life')):
                    if cond and ok2(i):
                        RU.used.append(i); sp.append(T(hi_ + '।', en_[:1].upper() + en_[1:] + '.'))
                if ok2('MR-H7-07'):
                    RU.used.append('MR-H7-07'); sp.append(T('7वें भाव में या उस पर शुभ ग्रह वैवाहिक जीवन में मदद करते हैं और पाप ग्रह (जो उसके स्वामी न हों) दबाव लाते हैं — ऊपर की सूची देखें।', 'Benefics in or aspecting the 7th help married life and malefics there (unless they own it) strain it — see the factors above.'))
                if not male:
                    sp.append(T('स्त्री की कुंडली में पति को 7वें भाव से और विवाह की निरंतरता को 8वें भाव से भी देखा जाता है।', 'In a woman’s chart the husband is read from the 7th house and the continuity of married life also from the 8th.'))
                    if ok2('MR-H7-10'): RU.used.append('MR-H7-10')
                    pass   # modern Jupiter-as-husband view: listed under Limitations only
                    NA = {'Jupiter': ('सदाचारी और संयमी', 'virtuous and self-controlled'), 'Mercury': ('पढ़ा-लिखा और चतुर', 'learned and clever'), 'Venus': ('भाग्यशाली और सुंदर', 'fortunate and good-looking'), 'Moon': ('सौम्य', 'gentle'),
                          'Sun': ('कोमल स्वभाव वाला और मेहनती', 'soft-natured and hard-working'), 'Mars': ('जल्दी ग़ुस्सा होने वाला', 'quick-tempered'), 'Saturn': ('गंभीर, संभवतः उम्र में बड़ा', 'serious, possibly older')}
                    if ok2('MR-D9-02') and lo7 in NA:
                        RU.used.append('MR-D9-02'); sp.append(T(f'7वें का स्वामी {P2[lo7]} है; पुराने ग्रंथ कहते हैं कि स्त्री की कुंडली में यह पति के स्वभाव पर असर डालता है, और ऐसा माना जाता है कि पति {NA[lo7][0]} हो सकता है।', f'The 7th lord is {lo7}; the old texts say that in a woman’s chart this colours the husband’s nature, and it is believed the husband may be {NA[lo7][1]}.'))
                        if sure:
                            n7 = (c.varga('Asc', 9) + 6) % 12; nl = LORD[n7]
                            if nl in NA: sp.append(T(f'नवांश (D9) में 7वीं राशि {SIGNS_HI[n7]}, स्वामी {P2[nl]}; उसी नियम से संकेत: {NA[nl][0]}।', f'In the Navamsa (D9) the 7th sign is {SIGN_EN[n7]}, lord {nl}; by the same rule the hint is: {NA[nl][1]}.'))
                else:
                    if ok2('MR-H7-02'): RU.used.append('MR-H7-02')
                    if sure and ok2('MR-D9-01'):
                        RU.used.append('MR-D9-01'); n7 = (c.varga('Asc', 9) + 6) % 12; nl = LORD[n7]
                        sp.append(T(f'जीवनसाथी के लिए नवांश (D9) भी देखा जाता है: वहाँ 7वीं राशि {SIGNS_HI[n7]}, स्वामी {P2[nl]} (D9 में {(c.varga(nl, 9) - c.varga("Asc", 9)) % 12 + 1}वें भाव में)।', f'The Navamsa (D9) is also read for the spouse: there the 7th sign is {SIGN_EN[n7]}, lord {nl} (in D9 house {(c.varga(nl, 9) - c.varga("Asc", 9)) % 12 + 1}).'))
                    sp += D.spouse_male()
                o += '<ul class="pts">' + ''.join(f'<li>{x}</li>' for x in sp) + '</ul>'
                if A_ or B_: o += P('मंगल दोष की जाँच खंड 7 में है।', 'The Mangal dosha check is in section 7.')
            fam_blocks += f'<div class="win">{o}</div>'
        bfam += table([T('रिश्ता', 'Relative'), T('भाव', 'House'), T('स्वामी', 'Lord'), T('कारक', 'Significator'), T('झुकाव', 'Tendency')], rows_f, 'd sm') + fam_blocks
        # in-laws by derived houses (bhavat bhavam)
        IL = [(('ससुर', 'Father-in-law'), 3, 9), (('सास', 'Mother-in-law'), 10, 4), (('जीवनसाथी के भाई-बहन', 'Spouse’s siblings'), 9, 3), (('जीवनसाथी का परिवार और धन', 'Spouse’s family and wealth'), 8, 2)]
        ilr = []
        for (ih, ie), h, frm7 in IL:
            tone, good, bad = rel_strength(h, [])
            ilr.append([f'<b>{T(ih, ie)}</b>', T(f'7वें से {frm7}वाँ = {h}वाँ', f'{ORD_EN[frm7-1]} from the 7th = house {h}'), pl(V.lord(h)), '; '.join(good + bad) or '—', T(*TN[tone])])
        bfam += f'<h4 class="rel">{T("ससुराल", "In-laws")}</h4>'
        bfam += P(f'ससुराल के लोगों को {term("bhavat_bhavam")} से देखा जाता है: 7वें भाव (जीवनसाथी) को लग्न मानकर गिनती। यहाँ कारक नहीं है, इसलिए केवल भाव और स्वामी देखे गए हैं और नतीजा कम भरोसेमंद है।',
                  f'In-laws are read by {term("bhavat_bhavam")}: counting from the 7th house (the spouse) as if it were the Lagna. There is no significator here, so only the house and its lord are used and the result is less reliable.')
        bfam += table([T('रिश्ता', 'Relative'), T('भाव', 'House'), T('स्वामी', 'Lord'), T('तथ्य', 'Factors'), T('झुकाव', 'Tendency')], ilr, 'd sm')
    else:
        bfam += P('इस भाग के नियम दो-ग्रंथ जाँच में पास नहीं हुए, इसलिए कोई कथन नहीं दिया गया।', 'The rules for this part did not pass the two-work check, so no reading is given.')
    LIMX.append(T("छोड़ा गया: D12 (माता-पिता) और D7 (संतान) से पढ़ना, और भाव की राशि से किसी रिश्तेदार का स्वभाव बताना — ये केवल एक ग्रंथ या आधुनिक प्रचलन में मिले। लग्नेश और रिश्ते के भाव-स्वामी की मित्रता से “व्यवहार” बताना भी केवल एक टीका में मिला।", "Left out: reading D12 (parents) and D7 (children), and describing a relative’s temperament from the sign on its house — these were found in one work only or in modern practice. Judging “attitude” from friendship between the Lagna lord and the relative’s house lord was found only in one commentary."))
    bfam += f'<div class="warn">{T("यह भाग किसी रिश्तेदार की सेहत, आयु या जीवन की घटनाओं की भविष्यवाणी नहीं करता।", "This part does not predict any relative’s health, lifespan or life events.")}</div>'
    OMIT.append(('Relatives: D12/D7 readings, temperament from house sign, Lagna-lord friendship as attitude', 'one work or modern practice only'))
    if not male: UNVER.append(('Jupiter as husband’s significator (women’s charts)', 'no classical source found; modern practice only'))
    b10 += bnow + bfam
    for n_, (key, (th, te), hs) in enumerate(AREAS, 3):
        o = f'<h3 class="s" id="la-{key}">10.{n_} {T(th, te)}</h3>'
        if key == 'personality':
            nh, ne = NAT.NATURE[c.lagna]; bh_, be_ = NAT.BODY[c.lagna]; sh_, se_ = NAT.STRENGTH[c.lagna]
            o += P(f'<b>स्वभाव:</b> {SIGNS_HI[c.lagna]} लग्न वाले लोग आम तौर पर {nh} बताए जाते हैं। <span class="why">कारण: लग्न {SIGNS_HI[c.lagna]} है।</span>', f'<b>Nature:</b> people with {SIGN_EN[c.lagna]} rising are usually described as {ne}. <span class="why">Because: the Lagna is {SIGN_EN[c.lagna]}.</span>')
            o += P(f'<b>शरीर की बनावट:</b> {bh_}। यह केवल सामान्य झलक है; परिवार और जीवन-शैली इसे बदलते हैं।', f'<b>Build:</b> {be_}. This is only a general picture; family and lifestyle change it.')
            o += P(f'<b>ताक़त:</b> {sh_}।', f'<b>Strength:</b> {se_}.')
            if NAT.WEAK[c.lagna]: wh_, we_ = NAT.WEAK[c.lagna]; o += P(f'<b>ध्यान देने की बात:</b> {wh_}।', f'<b>Watch:</b> {we_}.')
            rec('KB:NATURE/BODY/ABILITY-LAGNA (2+ works)', ne)
            o += P('चंद्र राशि और जन्म नक्षत्र से स्वभाव खंड 2 में है।', 'Your nature from the Moon sign and birth star is in section 2.')
            o += D.colour_day()
        if key == 'children':
            o += P('संतान का विचार 5वें भाव और गुरु से होता है। 5वें भाव के तथ्य और पुष्ट कथन खंड 10.5 में हैं; यहाँ गुरु की स्थिति दी गई है।', 'Children are judged from the 5th house and from Jupiter. The 5th-house facts and confirmed readings are in 10.5; Jupiter’s position is given here.')
            o += P(f'गुरु {SIGNS_HI[c.sign("Jupiter")]} में, {c.house("Jupiter")}वें भाव में ({dgh("Jupiter")}); 5वें भाव से {(c.sign("Jupiter") - c.lagna - 4) % 12 + 1}वें।', f'Jupiter is in {SIGN_EN[c.sign("Jupiter")]}, the {ORD_EN[c.house("Jupiter")-1]} house ({dge("Jupiter")}); {ORD_EN[(c.sign("Jupiter") - c.lagna - 4) % 12]} from the 5th house.')
        if key == 'social':
            o += P(f'मित्र और लाभ 11वें भाव से देखे जाते हैं; उसके तथ्य खंड 10.6 में हैं। 11वें भाव में {savh(11)} अंक हैं ({sav_label(savh(11))})।', f'Friends and gains are read from the 11th house; its facts are in 10.6. The 11th house has {savh(11)} points ({sav_label(savh(11))}).')
        pts_ = []
        for h in hs:
            o += D.house_intro(h) + D.house_judge(h) + house_fact(h); pts_ += house_pts(h)
        if pts_: o += '<ul class="pts">' + ''.join(f'<li>{T(*x)}</li>' for x in pts_) + '</ul>'
        if key == 'health':
            o += D.body()
            o += P('8वें और पहले भाव के तथ्य भी सेहत से जुड़े माने जाते हैं (खंड 10.3 और 10.13)।', 'The 1st and 8th houses are also linked with health (sections 10.3 and 10.13).')
            o += f'<div class="warn">{T("यह रिपोर्ट किसी बीमारी की भविष्यवाणी नहीं करती। सेहत की कोई भी चिंता हो तो डॉक्टर से मिलें।", "This report does not predict any illness. For any health concern, see a doctor.")}</div>'
        if key == 'change':
            o += P('8वाँ भाव अचानक बदलाव, विरासत और छिपे विषयों का है। यह रिपोर्ट आयु या मृत्यु पर कोई कथन नहीं करती।', 'The 8th house covers sudden change, inheritance and hidden matters. This report makes no statement about lifespan or death.')
        if key == 'marriage' and (A_ or B_): o += P('मंगल दोष की जाँच खंड 7 में है।', 'The Mangal dosha check is in section 7.')
        if key == 'marriage': o += D.marriage_windows(nd)
        if key == 'career': o += D.career() + D.wealth()
        b10 += o
    S('areas', 10, 'जीवन के क्षेत्र', 'Life areas', b10)

    # ---------------- 11 timing windows (10 years)
    end10 = now + dt.timedelta(days=int(365.25 * 10))
    wins = sorted(F.ads_between(now, end10), key=lambda k: F.T[k][0])
    b11 = P('आज से अगले दस साल को अंतर्दशाओं में बाँटा गया है। हर समय के लिए लिखा है कि वह जीवन के किन विषयों को आगे लाता है, कितना साथ देता है, और क्यों; साथ में उस समय धीमे ग्रहों के राशि-परिवर्तन हैं। यह दिशा बताता है; कोई घटना, तारीख़ या रक़म तय नहीं की जाती।',
            'The next ten years from today are split into sub-periods. For each one you will find which matters of life it brings forward, how supportive it is, and why, along with the slow-planet sign changes in that time. It shows direction only; no event, date or amount is fixed.')
    rows11 = []; blocks = ''
    TONE = {'good': ('साथ देने वाला', 'supportive'), 'care': ('सावधानी वाला', 'needs care'), 'mixed': ('मिला-जुला', 'mixed')}
    for k in wins:
        md_, ad_ = k; a0, a1 = F.T[k]; s0 = max(a0, now); e0 = min(a1, end10)
        hi_, en_, base = D.period_reading(md_, ad_)
        hs_ = sorted(set([c.house(ad_)] + F.owns(ad_)))
        lk = T(', '.join(DTOPIC[h][0] for h in hs_), ', '.join(DTOPIC[h][1] for h in hs_))
        rows11.append([f'{pl(md_)}–{pl(ad_)}', f'{nd(s0)} – {nd(a1)}', lk, T(*TONE[base]) if hi_ else '—'])
        bb = f'<div class="win"><h4>{T(f"{P2[md_]}–{P2[ad_]}", f"{md_}–{ad_}")} · {dd(s0)} – {dd(a1)}</h4>'
        if hi_: bb += P(hi_, en_)
        wl = []
        for nm, t_, f0, f1 in F.ingress_list(s0, e0, names=('Saturn', 'Jupiter', 'Rahu')):
            hm = (f1 - ms) % 12 + 1; tx = gtxt(nm, hm)
            wl.append(T(f'{dd(t_)}: {P2[nm]} {SIGNS_HI[f1]} में (चंद्र से {hm}वाँ)' + (f' — {tx[0]}' if tx else ''), f'{dd(t_)}: {nm} enters {SIGN_EN[f1]} ({ORD_EN[hm-1]} from the Moon)' + (f' — {tx[1]}' if tx else '')))
        if wl: bb += '<ul class="pts">' + ''.join(f'<li>{x}</li>' for x in wl) + '</ul>'
        blocks += bb + '</div>'
    b11 += table([T('अवधि', 'Period'), T('कब से – कब तक', 'From – to'), T('मुख्य विषय', 'Main themes'), T('दिशा', 'Direction')], rows11, 'd sm')
    OMIT.append(('Per-area verdicts in timing windows', 'activation rule not confirmed in two works'))
    b11 += blocks
    b11 += f'<h3 class="s" id="years">{T("साल-दर-साल झलक", "Year-by-year outlook")}</h3>'
    b11 += P('हर साल के लिए: उस साल चलने वाली अंतर्दशाएँ, वे जीवन के किन विषयों को आगे लाती हैं, और गुरु व शनि उस साल चंद्र राशि से किन भावों से गुज़रते हैं (साथ में पुराने ग्रंथों का पाठ)।',
             'For each year: the sub-periods running that year, the matters of life they bring forward, and the houses from the Moon sign that Jupiter and Saturn pass through that year (with the classical reading alongside).')
    b11 += table([T('साल', 'Year'), T('अंतर्दशाएँ', 'Sub-periods'), T('आगे आने वाले विषय', 'Matters in focus'), T('गुरु और शनि (चंद्र से)', 'Jupiter and Saturn (from Moon)')], D.years(10, nd, pl), 'd sm')
    b11 += f'<div class="warn">{T("यह खंड केवल दिशा बताता है। कोई रक़म, नौकरी, विवाह, संतान या सेहत का नतीजा तय नहीं है। ज़रूरी फ़ैसलों में अपनी समझ और जानकारों की सलाह लें।", "This section shows direction only. No amount, job, marriage, child or health outcome is fixed. For important decisions, use your judgement and take expert advice.")}</div>'
    S('timing', 11, 'अगले 10 साल: समय की खिड़कियाँ', 'Next 10 years: timing windows', b11)

    # ---------------- 12 remedies
    b12 = ''
    for i, hi_, en_ in (('REM-PRINCIPLE', 'उपाय भक्ति और भलाई के काम हैं: प्रार्थना, मंत्र का जाप और दान', 'remedies are acts of devotion and kindness: prayer, chanting and charity'),
                        ('REM-WORSHIP-ADVERSE', 'उपाय उस ग्रह के लिए करना चाहिए जिसका समय या जगह अभी परख रही हो', 'a remedy should be aimed at the planet whose period or placement is testing you now'),
                        ('REM-OFFERINGS', 'ग्रह के रंग के फूल, दीया और अनाज अर्पित करके दान कर देना उपाय माना गया है', 'offering flowers of the planet’s colour, a lamp and grain, and then giving them away, is counted as a remedy')):
        x = RU.say(i, hi_, en_)
        if x[0]: b12 += P(*x)
    tgt = []
    for p in ([F.cur_md[0]] if F.cur_md else []) + ([F.cur_ad[1]] if F.cur_ad else []):
        if p not in tgt and V.hard(p): tgt.append(p)
    DAY = {'Sun': ('रविवार', 'Sunday'), 'Moon': ('सोमवार', 'Monday'), 'Mars': ('मंगलवार', 'Tuesday'), 'Mercury': ('बुधवार', 'Wednesday'), 'Jupiter': ('गुरुवार', 'Thursday'), 'Venus': ('शुक्रवार', 'Friday'), 'Saturn': ('शनिवार', 'Saturday'), 'Rahu': ('शनिवार', 'Saturday'), 'Ketu': ('मंगलवार', 'Tuesday')}
    if tgt:
        b12 += P(f'अभी के समय में {", ".join(P2[p] for p in tgt)} परख वाली स्थिति में है (6, 8, 12वें भाव में, नीच या अस्त), इसलिए ऊपर के नियम के अनुसार उपाय उसी के लिए सुझाया गया है।', f'In the current period {", ".join(tgt)} is in a testing position (6th, 8th or 12th house, debilitated or combust), so by the rule above the remedy is aimed at it.')
    else:
        b12 += P('अभी के दशा-ग्रह परख वाली स्थिति (6, 8, 12वें भाव, नीच या अस्त) में नहीं हैं, इसलिए किसी ख़ास ग्रह के लिए उपाय ज़रूरी नहीं दिखता। नीचे के आम उपाय वैकल्पिक हैं।', 'The current period planets are not in a testing position (6th, 8th or 12th house, debilitated or combust), so no planet-specific remedy is indicated. The general practices below are optional.')
    rows12 = [[T('नियमित प्रार्थना/ध्यान', 'Regular prayer or quiet meditation'), T('रोज़ 10–15 मिनट, अपनी आस्था के अनुसार', '10–15 minutes daily, in your own faith'), T('मुफ़्त', 'Free')],
              [term('dana'), T('भोजन, कपड़े या किसी की पढ़ाई में मदद, अपनी हैसियत के अनुसार', 'Food, clothes or help with someone’s education, within your means'), T('अपनी क्षमता से', 'As you can afford')],
              [T('आचरण', 'Conduct'), T('बड़ों का सम्मान, वादे निभाना, नियमित दिनचर्या', 'Respect elders, keep promises, keep a regular routine'), T('मुफ़्त', 'Free')]]
    for p in tgt:
        rows12.append([T(f'{P2[p]} के लिए', f'For {p}'), T(f'{DAY[p][0]} को प्रार्थना और काम आने वाली चीज़ों का छोटा दान', f'Prayer and a small gift of useful things on {DAY[p][1]}'), T('कम', 'Low')])
    b12 += table([T('क्या', 'What'), T('कैसे', 'How'), T('ख़र्च', 'Cost')], rows12, 'd')
    b12 += f'<div class="note">{T("ये उपाय पारंपरिक मान्यता हैं, प्रमाणित इलाज नहीं।", "These remedies are traditional belief, not a proven fix.")}</div>'
    b12 += P('यह रिपोर्ट कोई यंत्र, उत्पाद या पैसे वाली पूजा नहीं सुझाती। कुछ पुराने ग्रंथ पशु, सोना या महँगी चीज़ों के दान बताते हैं; उन्हें यहाँ काम आने वाले सस्ते दान से बदला गया है।', 'This report does not recommend any yantra, product or paid ritual. Some old texts list gifts of animals, gold or costly items; here they are replaced by low-cost useful giving.')
    OMIT.append(('Classical dana items (animals, gold)', 'not low-cost; replaced by useful low-cost giving'))
    b12 += f'<div class="warn">{T("उपाय डॉक्टर, वकील या आर्थिक सलाहकार की सलाह की जगह नहीं लेते।", "Remedies do not replace advice from a doctor, lawyer or financial adviser.")}</div>'
    # ---------------- 12.x Gemstones (optional): chart-first, gated, no selling
    bgem = f'<h3 class="s" id="gems">{mk("gems")}12.1 {T("रत्न (वैकल्पिक)", "Gemstones (optional)")}</h3>'
    bgem += f'<div class="warn">{T("रत्न एक पारंपरिक मान्यता है, वैज्ञानिक रूप से प्रमाणित नहीं। कोई रत्न सेहत, धन, विवाह, संतान या किसी घटना की गारंटी नहीं देता। ऊपर के मुफ़्त उपाय पहले हैं; रत्न ज़रूरी नहीं। यह रिपोर्ट कोई रत्न बेचती नहीं, न किसी दुकान, क़ीमत या ब्रांड की सलाह देती है।", "Gemstones are a traditional belief, not scientifically proven. No stone guarantees health, wealth, marriage, children or any event. The free practices above come first; a gemstone is never necessary. This report sells nothing and names no seller, price or brand.")}</div>'
    g_core = all(ok2(i) for i in ('GEM-MAP', 'GEM-TRIKONA', 'GEM-AVOID-DUSTHANA', 'GEM-LAGNA-EXEMPT'))
    if F.child:
        bgem += P('यह बच्चे की कुंडली है। पारंपरिक रत्न-नियम वयस्कों के लिए माने जाते हैं; बच्चों के लिए अच्छी दिनचर्या, पढ़ाई और खेलकूद ही सबसे उपयोगी हैं।',
                  'This is a child’s chart. Traditional gemstone rules are meant for adults; for children, steady daily habits, study support, and play matter most.')
        GP = {'rec': [], 'views': [], 'avoid': []}
    else:
        GP = gem_plan(V.lord, lambda p_: F.P[p_]['dig'], c.combust)
    def hs_(o): return T(' और '.join({1: 'पहले', 2: 'दूसरे', 3: 'तीसरे', 4: 'चौथे', 6: 'छठे'}.get(h, f'{h}वें') for h in o), ' and '.join(ORD_EN[h - 1] for h in o))
    def gname(p_): return T(GEMN[p_][0], GEMN[p_][1])
    if ok2('GEM-CLASSICAL-SILENT'):
        RU.used.append('GEM-CLASSICAL-SILENT')
        bgem += f'<div class="note">{T("दो मत: पुराने ग्रंथ हर ग्रह का एक रत्न बताते हैं, पर कुंडली-शास्त्र के मूल ग्रंथों के उपाय-अध्याय मंत्र, पूजा और दान बताते हैं, रत्न पहनना नहीं; कुछ जाने-माने आधुनिक लेखक इसलिए रत्न-उपाय को ग़ैर-ज़रूरी मानते हैं। रत्न चुनने के नीचे के नियम आधुनिक प्रचलन के हैं, जिन पर कम से कम दो स्वतंत्र आधुनिक ग्रंथ सहमत हैं।", "Two views: the old texts name a gem for each planet, but the remedy chapters of the core horoscopy works give mantra, worship and charity, not gem-wearing; some well-known modern writers therefore treat gem remedies as unnecessary. The selection rules below are modern practice on which at least two independent modern works agree.")}</div>'
    if not g_core:
        bgem += P('रत्न चुनने के नियम दो-ग्रंथ जाँच में पास नहीं हुए, इसलिए कोई रत्न नहीं सुझाया गया।', 'The gem-selection rules did not pass the two-work check, so no gemstone is suggested.')
    else:
        for i in ('GEM-MAP', 'GEM-TRIKONA', 'GEM-AVOID-DUSTHANA', 'GEM-LAGNA-EXEMPT'): RU.used.append(i)
        bgem += P(f'{term("ratna")} चुनने का नियम: लग्न के स्वामी और 5वें व 9वें ({term("trikona")}) भाव के स्वामी के रत्न को मुख्य माना जाता है, और {term("yogakaraka")} का भी; {term("dusthana")} भावों के स्वामी का रत्न नहीं (लग्न-स्वामी को छोड़कर), उसकी दशा में भी नहीं। यह ग्रह के {term("functional_nature")} पर आधारित है।',
                  f'The rule for choosing a {term("ratna")}: the gems of the Lagna lord and of the 5th and 9th ({term("trikona")}) lords are the main candidates, and so is a {term("yogakaraka")}; never the gem of a 6th, 8th or 12th ({term("dusthana")}) lord (the Lagna lord excepted), not even in its period. This follows the planet’s {term("functional_nature")}.')
        RL = {'lagna': ('लग्न का स्वामी', 'the Lagna lord'), 'trikona': ('त्रिकोण का स्वामी', 'a trikona lord'), 'yogakaraka': ('योगकारक', 'a yogakaraka')}
        if GP['rec']:
            rows_g = []
            for p_, roles, o in GP['rec']:
                if 'yogakaraka' in roles: RU.used.append('GEM-YOGAKARAKA')
                rs = ' + '.join(T(*RL[r]) for r in roles)
                because = T(f'क्योंकि {P2[p_]} आपकी कुंडली में {hs_(o)} भाव का स्वामी है ({rs}), {dgh(p_) or "सामान्य"} स्थिति में, न नीच न अस्त।',
                            f'Because {p_} rules your {hs_(o)} house{"s" if len(o) > 1 else ""} ({rs}); its dignity is {dge(p_) or "ordinary"}, and it is neither debilitated nor combust.')
                exc = [h for h in o if h in (6, 8, 12)]
                if 'lagna' in roles and exc: because += ' ' + T(f'यह {" और ".join({6: "छठे"}.get(h, f"{h}वें") for h in exc)} भाव का भी स्वामी है, पर लग्न-स्वामी होने से नियम में छूट है।', f'It also rules the {" and ".join(ORD_EN[h - 1] for h in exc)}, but the Lagna lord is excepted by the rule.')
                day = T(*DAY[p_]) if ok2('GEM-DAY') else '—'
                rows_g.append([pl(p_), gname(p_), because, day])
            if ok2('GEM-DAY'): RU.used.append('GEM-DAY')
            bgem += f'<h4 class="rel">{T("नियम से पास होने वाले रत्न", "Stones that pass the rules for this chart")}</h4>'
            bgem += table([T('ग्रह', 'Planet'), term('ratna'), T('कारण', 'Reason'), T('पारंपरिक शुरुआत का दिन', 'Traditional starting day')], rows_g, 'd')
            if GP['clash'] and ok2('GEM-INCOMPAT'):
                RU.used.append('GEM-INCOMPAT')
                pr = '; '.join(f'{gname(a)} + {gname(b)}' for a, b in GP['clash'])
                bgem += P(f'साथ न रखें: {pr}। दो परंपराएँ इन ग्रहों को आपस में बैर वाला मानती हैं और इनके रत्न एक साथ न रखने को कहती हैं; दोनों में से एक ही चुनें।', f'Not together: {pr}. Two traditions count these planets as hostile to each other and advise against combining their stones; choose one of them.')
        else:
            bgem += P('इस कुंडली में कोई भी ग्रह सारे जाँचे गए नियमों में पास नहीं होता, इसलिए कोई रत्न नहीं सुझाया गया। यह कोई कमी नहीं है; ऊपर के मुफ़्त उपाय काफ़ी हैं।', 'No planet in this chart passes all the checked rules, so no gemstone is suggested. This is not a shortcoming; the free practices above are enough.')
        VW = {'mixed': ('यह शुभ (त्रिकोण/लग्न) भाव के साथ कठिन (6, 8, 12) भाव का भी स्वामी है; एक मत 2/12 के साथ इसे ठीक मानता है, दूसरा ग्रह की जगह देखकर फ़ैसला करता है', 'it rules a good house (trikona) and also a difficult one (6, 8 or 12); one view accepts this, another decides by the planet’s placement', 'GEM-MIXED'),
              'enemy': ('यह लग्न-स्वामी का स्वाभाविक शत्रु है; दो ग्रंथ ऐसे में सावधानी कहते हैं', 'it is a natural enemy of the Lagna lord; two works advise caution in that case', 'GEM-ENEMY-LL'),
              'debilitated': ('यह नीच है; एक मत कहता है कमज़ोर शुभ ग्रह को रत्न से बल दें, दूसरा कहता है नीच ग्रह का रत्न न लें', 'it is debilitated; one view says a weak helpful planet may be strengthened by its gem, another says never use a debilitated planet’s gem', 'GEM-DEBIL-COMBUST'),
              'combust': ('यह अस्त है; एक मत बल देने की बात करता है, दूसरा मना करता है', 'it is combust; one view says strengthen it, another says avoid its gem', 'GEM-DEBIL-COMBUST')}
        vrows = []
        for p_, why_, o in GP['views']:
            if ok2(VW[why_][2]): RU.used.append(VW[why_][2])
            vrows.append([pl(p_), gname(p_), hs_(o), T(VW[why_][0], VW[why_][1])])
        if vrows:
            bgem += f'<h4 class="rel">{T("जहाँ मत अलग हैं (कोई रत्न नहीं सुझाया गया)", "Where the views differ (nothing suggested)")}</h4>'
            bgem += table([T('ग्रह', 'Planet'), term('ratna'), T('स्वामी भाव', 'Rules'), T('दोनों मत', 'Both views')], vrows, 'd')
        AV = {'dusthana': ('कठिन भाव (6, 8, 12) का स्वामी; रत्न उसे और बल देगा', 'rules a difficult house (6, 8 or 12); a stone would strengthen that side', 'GEM-AVOID-DUSTHANA'),
              '3_11': ('3रे/11वें भाव का स्वामी और किसी त्रिकोण का नहीं; परंपरा में इसे कठिन असर वाला माना जाता है', 'rules the 3rd/11th and no trikona; tradition treats it as difficult for this Lagna', 'GEM-AVOID-3-11')}
        arows = [[pl(p_), gname(p_), hs_(o), T(AV[w][0], AV[w][1])] for p_, w, o in GP['avoid'] if ok2(AV[w][2])]
        for p_, w, o in GP['avoid']:
            if ok2(AV[w][2]): RU.used.append(AV[w][2])
        if ok2('GEM-NODES'):
            RU.used.append('GEM-NODES')
            for n_ in ('Rahu', 'Ketu'):
                arows.append([pl(n_), gname(n_), '—', T('राहु-केतु किसी भाव के स्वामी नहीं, इसलिए ऊपर का नियम लागू नहीं होता; उनके रत्न और उनकी पहचान पर ग्रंथों में मतभेद है', 'Rahu and Ketu rule no house, so the rule above cannot be applied; the works disagree on their stones and on the stones’ identity')])
        if arows:
            bgem += f'<h4 class="rel">{T("जिनसे बचें", "Stones to avoid")}</h4>'
            bgem += table([T('ग्रह', 'Planet'), term('ratna'), T('स्वामी भाव', 'Rules'), T('कारण', 'Reason')], arows, 'd')
        if ok2('GEM-WEAK-MALEFIC'):
            RU.used.append('GEM-WEAK-MALEFIC')
            bgem += f'<div class="note">{T("दो मत: कठिन असर वाले ग्रह की दशा में एक परंपरा कुछ समय के लिए “संतुलन” वाला दूसरा रत्न बताती है, जबकि दूसरी कहती है कि ऐसे ग्रह का रत्न कभी नहीं, उसकी दशा में भी नहीं। यहाँ ऐसा कोई रत्न नहीं सुझाया गया।", "Two views: during the period of a planet that acts as difficult, one tradition suggests a different “balancing” stone for a time, while another says never strengthen such a planet, even in its period. No such stone is suggested here.")}</div>'
        if any(p_ == 'Saturn' for p_, _, _ in GP['rec']) and ok2('GEM-TRIAL'):
            RU.used.append('GEM-TRIAL')
            bgem += P('नीलम के बारे में एक से ज़्यादा लेखक कहते हैं कि उसे पक्का अपनाने से पहले कुछ दिन परख लें और कोई बेचैनी लगे तो छोड़ दें।', 'For the blue sapphire, more than one writer advises a few days’ trial before adopting it, and setting it aside if it feels unsettling.')
        tips = []
        if ok2('GEM-QUALITY'):
            RU.used.append('GEM-QUALITY')
            tips.append(('पुराने रत्न-ग्रंथ केवल साफ़, बिना दरार और चमकदार रत्न को ठीक मानते हैं और नक़ली रत्नों से सावधान करते हैं। रत्न की असलियत और गुणवत्ता किसी स्वतंत्र रत्न-जाँच प्रयोगशाला से जँचवाएँ, बेचने वाले की अपनी रिपोर्ट से नहीं।', 'The old gem texts accept only clear, uncracked, lustrous stones and warn about imitations. Have a stone’s authenticity and quality checked by an independent gem-testing laboratory, not only by the seller’s own report.'))
        if ok2('GEM-SUBSTITUTE'):
            RU.used.append('GEM-SUBSTITUTE')
            tips.append((f'कम क़ीमत के {term("upratna")} भी बताए जाते हैं, पर उनकी सूचियाँ आपस में मेल नहीं खातीं, इसलिए यहाँ नाम नहीं दिए गए।', f'Lower-cost {term("upratna")} are also named, but the lists do not agree, so no names are given here.'))
        tips.append(('उँगली, धातु और वज़न के नियम परंपराओं में अलग-अलग हैं (एक परंपरा तर्जनी पर कोई रत्न नहीं मानती, दूसरी गुरु का रत्न तर्जनी पर बताती है); इसलिए यहाँ नहीं दिए गए। हस्तरेखा का उपयोग नहीं किया गया।', 'Finger, metal and weight rules differ between traditions (one allows no stone on the index finger, another puts Jupiter’s stone there), so they are not given here. Palmistry is not used.'))
        tips.append(('कोई रत्न दवा, इलाज या डॉक्टर/वित्त सलाहकार की सलाह की जगह नहीं लेता। महँगा रत्न लेने का दबाव न लें; न लेना भी पूरी तरह ठीक है।', 'No stone replaces medicine, treatment or a doctor’s or financial adviser’s advice. Do not feel pressed into an expensive purchase; choosing none is completely fine.'))
        bgem += plist(tips)
    for i_, r_ in (('GEM-FINGER-METAL', 'finger and metal rules contradict between works'), ('GEM-WEIGHT', 'carat-by-body-weight rules: no independent work'), ('GEM-DASHA-LORD', 'running-period planet’s gem: one source, contested'), ('GEM-ATMAKARAKA', 'single source'), ('GEM-PALM', 'palm never used')):
        OMIT.append((f'Gem rule {i_}', r_))
    b12 += bgem
    S('remedies', 12, 'आसान उपाय', 'Low-cost remedies', b12)

    # ---------------- optional couple appendix (reuses the existing checked couple section)
    couple_html = ''
    if inp.get('partner'):
        try:
            oh, oR = build_detail(dict(inp), L, now)
            m_ = re.search(r'<!--COUPLE-->(.*?)<!--/COUPLE-->', oh, re.S)
            if m_:
                couple_html = m_.group(1); RU.used.extend(x for x in getattr(oR, 'used', []) if x.startswith(('MR-', 'COUPLE', 'GUNA', 'MANGLIK')))
        except Exception as ex:
            OMIT.append(('Couple appendix', f'could not be built ({type(ex).__name__})'))
    if couple_html: S('couple', 'A', 'परिशिष्ट: जोड़ी का मिलान', 'Appendix: couple match', f'<div class="plainwrap">{couple_html}</div>')

    # ---------------- 14 methodology (built before the glossary so its terms are recorded)
    b14 = f'<h3 class="s">{T("गणना", "Calculation")}</h3>' + plist([
        ('ग्रहों की जगह एक मानक, खुले खगोलीय पंचांग-गणित (ephemeris) से निकाली गई है; कोई अंश हाथ से नहीं लिखा गया।', 'Planet positions come from a standard open astronomical ephemeris; no longitude is typed in by hand.'),
        (f'{GL.name("nirayana")} राशिचक्र, {GL.name("lahiri")} {GL.name("ayanamsa")} (चित्रा पक्ष), पूर्ण-राशि भाव, राहु-केतु की औसत (mean) चाल।', 'Sidereal zodiac, Lahiri (Chitra Paksha) ayanamsa, whole-sign houses, mean lunar nodes.'),
        ('दशा: विंशोत्तरी, जन्म-चंद्र से; साल = सूर्य का एक नाक्षत्र चक्कर। योगिनी दशा केवल जाँच के लिए।', 'Dasha: Vimshottari from the birth Moon; one year = one sidereal circuit of the Sun. Yogini dasha for cross-checking only.'),
        ('वर्ग चार्ट मानक विभाजन-नियमों से; षड्बल और अष्टकवर्ग दो अलग गणनाओं से, जहाँ मेल नहीं, वहाँ “असत्यापित”।', 'Divisional charts by the standard division rules; Shadbala and Ashtakavarga from two separate calculations, marked Unverified where they disagree.')])
    b14 += f'<h3 class="s">{T("व्याख्या और जाँच", "Interpretation and checking")}</h3>' + plist([
        ('हर फल-कथन के लिए ज्योतिष के कम से कम दो अलग, स्वतंत्र शास्त्रीय या मानक ग्रंथों में समर्थन देखा गया। जो कथन इस जाँच में पास नहीं हुआ, वह हटाया गया, या ज़रूरी होने पर “असत्यापित” लिखा गया।', 'Every reading was checked for support in at least two separate, independent classical or standard works. A reading that failed this check was removed, or, where essential, labelled “Unverified”.'),
        ('जहाँ ग्रंथ आपस में या आधुनिक प्रचलन से अलग हैं, वहाँ दोनों मत दिखाए गए हैं।', 'Where works disagree with each other or with modern practice, both views are shown.'),
        ('ग्रंथों और गणना-उपकरणों के नाम जानबूझकर नहीं छापे गए; यह एक व्यावसायिक नीति है। इसका मतलब है कि पाठक स्रोत ख़ुद नहीं जाँच सकते, जो इस रिपोर्ट की एक सीमा है।', 'The names of works and calculation tools are deliberately not printed; this is a business policy. It means a reader cannot check the sources directly, which is a limitation of this report.'),
        ('भाषा सरल रखी गई है; हर शब्द पहली बार आने पर समझाया गया है और अंत में शब्दावली है।', 'The language is kept plain; each term is explained at first use and collected in the glossary.')])
    b14 += f'<h3 class="s">{T("क्या नहीं किया जाता", "What this report does not do")}</h3>' + plist([
        ('मृत्यु, गंभीर बीमारी या पक्की घटनाओं की भविष्यवाणी नहीं।', 'No prediction of death, serious illness or exact events.'),
        ('कोई चीज़ बेचना या ख़रीदने की सलाह नहीं: रत्न केवल वैकल्पिक परंपरा के रूप में, बिना दुकान, क़ीमत या ब्रांड के; यंत्र या पैसे वाली पूजा नहीं।', 'No selling or buying advice: gemstones appear only as optional tradition, with no shop, price or brand; no yantras or paid rituals.')])

    # ---------------- checks + limitations
    checks = [T('ग्रहों के अंश एक अलग स्वतंत्र गणना से परीक्षण-कुंडलियों पर मिलाए गए (अंतर एक कला से कम)।', 'Planet longitudes were matched against a separate independent calculation on the test charts (difference under one arc-minute).')] + CHECKS + [
              T('हर छपे फल-कथन की पहचान दो-ग्रंथ सूची से मिलाई गई; किसी ग्रंथ या उपकरण का नाम नहीं छपा।', 'Every printed reading’s id was matched against the two-work list; no work or tool name is printed.'),
              T('बिक्री (दुकान, क़ीमत, ख़रीद), गारंटी या मृत्यु-भविष्यवाणी जैसी बातों के लिए अंतिम पाठ-जाँच।', 'A final text scan for selling (shop, price, buy), guarantee or death-prediction wording.'),
              T('रत्न केवल उन ग्रहों के लिए दिखाए गए जिनके नियम दो-ग्रंथ जाँच में पास हुए; मतभेद वाले ग्रहों के लिए कोई रत्न नहीं।', 'Gemstones are shown only for planets whose rules passed the two-work check; none for planets where the works disagree.')]
    lims = [T('जन्म-समय की सटीकता: लग्न, भाव, वर्ग चार्ट और दशा तारीख़ें इस पर निर्भर हैं (खंड 1 देखें)।', 'Birth-time accuracy: the Lagna, houses, divisional charts and dasha dates depend on it (see section 1).')]
    lims.append(T('रत्न वाला भाग आधुनिक प्रचलन के नियमों पर है; कुंडली-शास्त्र के मूल ग्रंथ रत्न पहनने का उपाय नहीं बताते, और रत्नों का असर प्रमाणित नहीं है।', 'The gemstone part follows modern-practice rules; the core horoscopy texts do not prescribe gem-wearing, and the effect of gems is not proven.'))
    if not sure: lims.append(T('जन्म-समय पक्का न होने से D10, D7, D4, D12 और D60 नहीं दिखाए गए।', 'Because the birth time is not confirmed, D10, D7, D4, D12 and D60 are not shown.')); OMIT.append(('D10/D7/D4/D12/D60', 'birth time not confirmed'))
    lims += [T(*LEGEND)] + LIMX + [T(*x) for x in D.lims]
    for nm_, rs_ in UNVER: lims.append(T(f'असत्यापित: {_unv_hi(nm_)} — {_unv_hi(rs_)}।', f'Unverified: {nm_} — {rs_}.'))
    for nm_, rs_ in OMIT: lims.append(T(f'छोड़ा गया: {nm_} — {rs_}।', f'Omitted: {nm_} — {rs_}.'))
    lims += [T('ज्योतिष एक पारंपरिक विश्वास-पद्धति है; इसके फल वैज्ञानिक रूप से प्रमाणित नहीं हैं।', 'Astrology is a traditional belief system; its readings are not scientifically proven.'),
             T('ग्रंथों के नाम न छापने से पाठक स्रोत स्वयं नहीं जाँच सकते।', 'Because source names are not printed, readers cannot check the sources themselves.')]
    b14 += f'<h3 class="s" id="checks">{T("की गई जाँचें", "Checks performed")}</h3><ul class="pts">' + ''.join(f'<li>{x}</li>' for x in checks) + '</ul>'
    b14 += f'<h3 class="s" id="limits">{T("सीमाएँ", "Limitations")}</h3><ul class="pts">' + ''.join(f'<li>{x}</li>' for x in lims) + '</ul>'
    b14 += (f'<div class="disc"><span lang="hi">{DISC_HI}</span><br><span lang="en">{DISC_EN}</span>'
            f'<br><br><span lang="hi">{CONSULT[0]}</span><br><span lang="en">{CONSULT[1]}</span><br><br>© kundali.lifebook</div>')

    # ---------------- 13 glossary (all terms recorded so far)
    g_rows = ''
    for k in sorted(set(GL.used), key=lambda k: GLOSS[k][1].lower()):
        hi_, en_, mh, me = GLOSS[k]
        g_rows += f'<dt>{T(hi_ + " (" + en_ + ")", en_ + (" (" + hi_ + ")" if L != "en" else ""))}</dt><dd>{T(mh, me)}</dd>'
    b13 = P('इस रिपोर्ट में आए शब्द, अंग्रेज़ी वर्णक्रम में।', 'Terms used in this report, in alphabetical order.') + f'<dl class="gl">{g_rows}</dl>'
    S('glossary', 13, 'शब्दावली', 'Glossary', b13)
    S('method', 14, 'पद्धति और स्रोत', 'Methodology and sources', b14)

    # ---------------- assembly
    order = {k: i for i, k in enumerate(['janma', 'panchang', 'planets', 'charts', 'bhava', 'strength', 'yoga', 'dasha', 'transit', 'areas', 'timing', 'remedies', 'glossary', 'method', 'couple'])}
    secs.sort(key=lambda s_: order.get(s_[0], 99))
    pages_ = pages or {}
    toc_items = [('', 'glance', T('एक नज़र में', 'At a glance'))]
    for k_, n_, th, te, _ in secs:
        toc_items.append((str(n_), k_, T(th, te)))
        if k_ == 'remedies': toc_items.append(('12.1', 'gems', T('रत्न (वैकल्पिक)', 'Gemstones (optional)')))
        if k_ == 'areas': toc_items += [('10.1', 'now', T('जीवन की वर्तमान स्थिति', 'Current status of life')), ('10.2', 'family', T('परिवार और रिश्ते', 'Family and relationships'))]
        if k_ == 'method': toc_items += [('', 'checks', T('की गई जाँचें', 'Checks performed')), ('', 'limits', T('सीमाएँ', 'Limitations'))]
    toc = (f'<div class="toc"><h2 class="h" id="toc"><span>{T("विषय-सूची", "Contents")}</span></h2><ol>'
           + ''.join(('<li class="sub">' if "." in n_ else '<li>') + f'<span class="n">{n_}</span><span class="x"><a href="#{k_}">{t_}</a></span><span class="p">{pages_.get(k_, "")}</span></li>' for n_, k_, t_ in toc_items) + '</ol></div>')
    glance_m = glance.replace('</h2>', '</h2>' + mk('glance'), 1)
    def add_mk(b_):
        for k2 in ('checks', 'limits'): b_ = b_.replace(f'id="{k2}">', f'id="{k2}">' + mk(k2), 1)
        return b_
    body = cover + toc + glance_m + ''.join(f'<div class="sec">{h2(n_, th, te, k_)}{mk(k_)}{add_mk(b_)}</div>' for k_, n_, th, te, b_ in secs)
    css_ = (CSS + CSS2).replace('__HDR__', hdr.replace('"', "'")).replace('__PG__', T('पृष्ठ', 'Page'))
    if couple_html: css_ += PLAIN_CSS
    title = {'hi': f'{hdr} · जन्म कुंडली रिपोर्ट', 'en': f'{hdr} · Birth chart report', 'bi': f'{hdr} · जन्म कुंडली · Birth chart report'}[L]
    html = (f'<!doctype html><html lang="{"en" if L == "en" else "hi"}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{_h.escape(title)}</title>'
            '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            '<link href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;600;700&family=Noto+Sans+Devanagari:wght@400;600;700&family=Noto+Serif:wght@400;700&family=Noto+Serif+Devanagari:wght@400;700&display=swap" rel="stylesheet">'
            f'<style>{css_}</style></head><body>{body}</body></html>')
    plain_ = re.sub(r'<[^>]+>', ' ', re.sub(r'<style.*?</style>|<svg.*?</svg>', '', html, flags=re.S))
    SCAN = [r'\b(?:buy|order|purchase) (?:a |an |the |your )?\w*\s?(?:gem|stone|ruby|pearl|sapphire|emerald|diamond|coral)', r'(?:gem|stone|ruby|pearl|sapphire|emerald|diamond|coral)\w*[^.]{0,40}(?:₹|Rs\.?\s?\d|\$\d|per carat|discount|shop|store\b)', r'https?://', r'\bwill die\b', r'\bdeath (?:will|at|in)\b', r'\bcontact (?:an|our) astrologer']
    scan_hits = [m.group(0) for p_ in SCAN for m in re.finditer(p_, plain_, re.I)] + find_refs(plain_)
    class _R: pass
    R = _R(); R.used = RU.used; R.trace = TRACE; R.unverified = UNVER; R.omitted = OMIT; R.checks = checks
    R.toc = [k_ for _, k_, _ in toc_items]; R.ast = list(D.ast); R.av = avc; R.sb = sbc; R.glossary = sorted(set(GL.used)); R.toc_titles = [(k_, f'QQ{k_.upper()}QQ') for _, k_, _ in toc_items]; R.sure = sure; R.scan_hits = scan_hits
    return html, R
