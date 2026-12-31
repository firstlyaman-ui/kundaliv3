"""Basic Kundali: two essential birth charts, followed by plain life chapters."""
from collections import defaultdict
from datetime import datetime
from html import escape
import re

from ..report import WebReport, Lg, norm_input, compute, make_P
from ..render_pdf import css
from .. import i18n
from .birth_charts import BIRTH_CHART_CSS, render_birth_charts

TOPICS = {
    'personality': ('व्यक्तित्व और स्वभाव', 'Personality and habits'),
    'mind': ('मन और भावनाएँ', 'Thoughts and feelings'),
    'career': ('काम और करियर', 'Work and career'),
    'money': ('आमदनी, बचत और खर्च', 'Income, savings and spending'),
    'relationships': ('विवाह और रिश्ते', 'Marriage and relationships'),
    'family': ('घर और परिवार', 'Home and family'),
    'family_culture': ('पारिवारिक संस्कार और रीति-रिवाज', 'Family values and traditions'),
    'mother': ('माता और मातृ-संबंध', 'Your relationship with your mother'),
    'father': ('पिता और पितृ-संबंध', 'Your relationship with your father'),
    'siblings': ('भाई-बहन और साथ का रिश्ता', 'Siblings and family bonds'),
    'marriage': ('विवाह और साझा जीवन', 'Marriage and shared life'),
    'spouse': ('जीवनसाथी और वैवाहिक तालमेल', 'Spouse and marital dynamics'),
    'child_nature': ('बच्चों के साथ आपका संबंध', 'Your relationship with children'),
    'education': ('पढ़ाई और कौशल', 'Education and skills'),
    'property': ('घर, संपत्ति और स्थिरता', 'Housing and stability'),
    'travel': ('यात्रा और स्थान परिवर्तन', 'Travel and relocation'),
    'conflicts': ('मतभेद और कठिनाइयाँ', 'Challenges and disagreements'),
    'spirituality': ('आस्था और जीवन के मूल्य', 'Beliefs and values'),
    'health': ('स्वास्थ्य की दिनचर्या', 'Health and daily routine'),
    'children': ('बच्चे और परवरिश', 'Children and parenting'),
    'friends': ('दोस्त और साथ सीखना', 'Friendships and learning together'),
}
ADULT_KEYS = ('personality','mind','career','money','education','family','family_culture','mother','father',
              'siblings','relationships','marriage','spouse','children','child_nature','property','travel',
              'conflicts','spirituality','health')
CHILD_KEYS = ('personality','mind','education','child_nature','family','family_culture','mother','father','siblings','friends','health','spirituality')
STATUSES = {'unspecified','unmarried','married','separated','divorced','widowed'}

def _status(R):
    value = R.inp.get('marital_status', 'unspecified')
    return value if not R.F.child and value in STATUSES else 'unspecified'

def _keys(R):
    if R.F.child: return CHILD_KEYS
    # Describe qualities valued in a partner, never infer an actual person's
    # private traits. Existing-bond details are used only for married readers.
    return tuple(k for k in ADULT_KEYS if k != 'spouse' or _status(R) in ('married','unmarried','unspecified'))

def _topic_title(R,key):
    if key == 'relationships':
        return ('भावनात्मक जुड़ाव','Emotional connection') if _status(R)=='married' else ('रिश्ते और भावनात्मक जुड़ाव','Relationships and emotional connection')
    if key == 'child_nature' and R.F.child:
        return ('बच्चे का स्वभाव और सही मार्गदर्शन','The child’s nature and guidance')
    if key == 'spouse':
        return ('जीवनसाथी में आपके लिए क्या महत्वपूर्ण है','What you value in a spouse') if _status(R)=='married' else ('जीवनसाथी में क्या देखें','Qualities to look for in a partner')
    if key == 'marriage':
        return {'married':('वैवाहिक जीवन','Married life'),
                'unmarried':('विवाह की संभावनाएँ','Marriage prospects'),
                'separated':('अलगाव और रिश्तों पर विचार','Separation and relationships'),
                'divorced':('तलाक के बाद रिश्तों पर विचार','Relationships after divorce'),
                'widowed':('जीवनसाथी की याद और रिश्ते','Remembering a spouse and relationships')}.get(_status(R), TOPICS[key])
    return TOPICS[key]


# Keep the same classic charts/typography; the reading itself is calm and spacious.
READING_CSS = """
.basic-cover{background:#f6f7f3;border:1px solid #bdcbbf;border-radius:12px;padding:24px;margin:0 0 20px;color:#263f39;text-align:center}
.basic-cover h1{margin:8px 0;color:#263f39;font-size:29px}
.basic-cover p{margin:8px 0;line-height:1.55;text-align:center}
.basic-cover .brand{font:600 13px sans-serif;letter-spacing:.12em}
.basic-intro{margin:18px 0}
.basic-intro p,.reading-chapter p,.reading-period p{font-size:16px;line-height:1.7;margin:0 0 12px;text-align:left}
.reading-chapter,.reading-period{margin:17px 0;padding:14px 0;border-top:1px solid #d8ded6}
.reading-chapter h2,.reading-period h3,.basic-outlook h2,.basic-method h2,.basic-intro h2{color:#36544a;margin:0 0 9px;line-height:1.35}
.reading-chapter .conclusion{font-weight:600;color:#243e34}
.basic-date{font-size:15px;font-weight:700;color:#3c554b}
.basic-method{margin-top:20px;padding-top:10px;border-top:1px solid #d8ded6}
.basic-method p{font-size:13px;line-height:1.55;text-align:left}
.basic-cover .bien,.reading-chapter .bien,.reading-period .bien{display:block;font-weight:normal}
@media screen{
  body{max-width:940px;margin:0 auto;padding:clamp(12px,3vw,28px);box-sizing:border-box}
  .basic-cover,.reading-chapter,.reading-period{overflow-wrap:anywhere}
  .basic-cover h1{font-size:clamp(24px,6vw,29px)}
}

@media print{
.basic-cover{padding:7mm;margin:0 0 5mm;border-radius:0}
.basic-cover h1{font-size:21pt}.basic-cover p{font-size:11pt}
.basic-intro p,.reading-chapter p,.reading-period p{font-size:11pt;line-height:1.65}
.reading-chapter,.reading-period{padding:3mm 0;margin:4mm 0}
.reading-chapter h2,.reading-period h3{break-after:avoid}
.reading-chapter p,.reading-period p{orphans:3;widows:3}
.basic-method{break-inside:avoid}.basic-method p{font-size:9.5pt;line-height:1.5}
}
"""

def _prepare(inp, L, now, computed):
    inp = norm_input(inp)
    now = now or datetime.now()
    c, pj, tr, F = computed or compute(inp, now)
    R = WebReport(c, pj, tr, None, now, now.date(), Lg(L), {}, F)
    R.T = F.T
    R.facts = F
    R.inp = inp
    R.P = make_P(F, R, R.lg, inp)
    R.partner = None
    R.partner_requested = bool(inp.get('partner')) and not F.child
    if R.partner_requested:
        from ..compute import make_chart
        q = norm_input(inp['partner'])
        pc = make_chart(q['name_en'],q['Y'],q['M'],q['D'],q['h'],q['mi'],q.get('s',0),
                        q['tz'],q['lat'],q['lon'],q['place_en'])
        if (now.year,now.month,now.day) >= (pc.local.year+18,pc.local.month,pc.local.day):
            R.partner = dict(av=pc.avakahada(), gender=q['gender'], c=pc)
    return R

def _t(R, hi, en):
    return R.lg.t(escape(str(hi)), escape(str(en)))

def _p(R, pair, cls=''):
    attr = f' class="{cls}"' if cls else ''
    return f'<p{attr}>{_t(R, *pair)}</p>'

def _shell(R, body):
    L = R.lg.L
    title = escape(str(R.P['hdr'])) + ' · ' + ('मूल जन्म-पत्रिका' if L == 'hi' else 'Basic Kundali')
    # The two chart diagrams use traditional geometry; the page frame is
    # recoloured locally (do not change the retired classic renderer).
    base_css = i18n.page_css(css("मूल जन्म-पत्रिका" if L=="hi" else "Basic Kundali",brand_hi="Kedia Labs"),L).replace("PRIVATE · classic", "PRIVATE · Basic Kundali")
    for old,new in (("C62828","789184"),("B8902F","B8B5A8"),("A31B1B","36544A"),
                    ("5E1224","36544A"),("D9731A","526D60")):
        base_css = base_css.replace("#"+old,"#"+new).replace("%23"+old,"%23"+new)
    return (f'<!doctype html><html lang="{"en" if L == "en" else "hi"}"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{title}</title><link href="https://fonts.googleapis.com/css2?family=Martel:wght@400;600;700;800&family=Mukta:wght@400;500;600;700&family=Noto+Serif+Devanagari:wght@400;600;700&display=swap" rel="stylesheet">'
            f'<style>{base_css}{i18n.EXTRA_CSS}</style></head><body>{body}</body></html>')

def _cover(R):
    return (f'<header class="basic-cover"><div class="brand">KUNDALI · KEDIA LABS</div>'
            f'<h1>{_t(R, "मूल जन्म-पत्रिका", "Basic Kundali")}</h1>'
            f'<p><strong>{R.P["hdr_html"]}</strong></p><p>{R.P["strip"]}</p>'
            f'<p>{_t(R, "तैयार करने की तारीख", "Prepared on")}: {R.lg.d(R.PREPARED)}</p>'
            f'<p>{_t(R, "ज्योतिष की परंपरा पर आधारित निजी जीवन-वाचन।", "A personal reading based on the traditional practice of Jyotish.")}</p></header>')

def _intro(R, preview=False):
    text = (
        ('इस पत्रिका में बच्चे के स्वभाव, सीखने के तरीके, भावनाओं और पारिवारिक वातावरण पर बात है। भविष्य की नौकरी, विवाह या संतान का निर्णय बच्चे की जन्म-पत्रिका से नहीं किया जा सकता।',
         "This reading focuses on the child's temperament, ways of learning, emotions and family environment. A child's birth chart cannot determine a future job, marriage or parenthood.")
        if R.F.child else
        ('यह पत्रिका आपके स्वभाव, काम, धन, परिवार और रिश्तों के बारे में आसान शब्दों में समझाती है। कठिन बातों को भी सीधे बताया गया है।',
         'This reading explains personality, work, money, family and relationships in ordinary words. It also discusses difficulties directly.')
    )
    body = _p(R, text)
    body += _p(R, ('इन बातों को ज्योतिषीय परंपरा की व्याख्या मानें, तय घटनाएँ नहीं। जन्म-समय की सटीकता गणना बदल सकती है। यह चिकित्सा, वित्त या कानूनी सलाह नहीं है।',
                   'Treat these as traditional astrological interpretations, not established events or scientific forecasts. Birth-time accuracy can change the calculations. This is not medical, financial or legal advice.'))
    if R.pj.get('mismatch'):
        body += _p(R, ('गणना की तुलना में अंतर मिला है। निष्कर्ष को सावधानी से पढ़ें।', 'A position discrepancy was found in the calculation comparison; interpret the reading with caution.'))
    if not preview:
        body += _p(R, ('जन्म-विवरण के बाद मुख्य जन्म-कुंडली है। आगे का फल सरल शब्दों में दिया गया है; चित्र समझना जरूरी नहीं है।',
                       'The birth chart follows the birth details. The chapters explain the reading in ordinary words; you need not interpret the diagram.') if R.F.child else ('जन्म-विवरण के बाद दो मुख्य कुंडलियाँ हैं। आगे का फल सरल शब्दों में दिया गया है; चित्र समझना जरूरी नहीं है।',
                       'The two essential birth charts follow the birth details. The chapters explain the reading in ordinary words; you need not interpret the diagrams.'))
    ident = "preview-guide" if preview else "reader-guide"
    return f'<section class="basic-intro" id="{ident}"><h2>{_t(R,"कैसे पढ़ें","How to read this report")}</h2>{body}</section>'

def _chapter(R, key, data, seen=None):
    body = _p(R, data['conclusion'], 'conclusion')
    seen = seen if seen is not None else set()
    seen.add(data['conclusion'])
    for pair in data['body']:
        if pair not in seen:
            body += _p(R,pair)
            seen.add(pair)
    return f'<section class="reading-chapter" id="reading-{key}"><h2>{_t(R,*_topic_title(R,key))}</h2>{body}</section>'

def _as_day(value):
    return value.date() if isinstance(value, datetime) else value

def _outlook(R, topics):
    beginning = R.NOW.date()
    try: ending = beginning.replace(year=beginning.year+5)
    except ValueError: ending = beginning.replace(year=beginning.year+5, day=28)
    if R.F.child:
        body = _p(R, ('इस उम्र में भविष्य की घटनाओं की भविष्यवाणी नहीं की गई है। अगले पाँच साल में बच्चे को सुरक्षित वातावरण, खेलने और सीखने के अवसर, तथा भावनाएँ व्यक्त करने की जगह दें। समय के साथ बच्चे की अपनी रुचियों और जरूरतों को देखें।',
                      'At this age the reading does not assign future events. Over the next five years, give the child a safe environment, opportunities to play and learn, and space to express feelings. Notice the child’s own interests and needs as they develop.'))
        return f'<section class="basic-outlook" id="timing"><h2>{_t(R,"आगामी पाँच वर्ष","The next five years")}</h2><p class="basic-date">{R.lg.d(beginning)} – {R.lg.d(ending)}</p>{body}</section>'
    grouped = defaultdict(list)
    for key, data in topics:
        for period in data['periods']:
            start, end = _as_day(period['start']), _as_day(period['end'])
            if end <= beginning or start >= ending:
                continue
            pair = (max(start, beginning), min(end, ending))
            if period['text'] not in [p[1] for p in grouped[pair]]:
                grouped[pair].append((start, period['text'], end, key, period['trace'], period.get('priority',0)))
    content = _p(R, ('पाँच साल के भीतर आने वाले समय-खंड दिए गए हैं। यदि कोई अवधि पाँच साल की सीमा से बाहर जाती है, तो केवल इस पत्रिका में आने वाला हिस्सा दिखाया गया है। हर अवधि में केवल प्रमुख विषय चुने गए हैं। ये ध्यान देने के संकेत हैं, तय घटनाएँ नहीं।',
                     'These are the periods falling within the next five years. Where a period extends beyond the report window, only the part inside it is shown. Only the principal themes are selected for each period. They indicate what to consider, not guaranteed events.'))
    last_shown = set()
    for (start, end), items in sorted(grouped.items()):
        from ..books.plain_reading import period_age_pair
        age = _t(R,*period_age_pair(R.F.c.local, start, end))
        content += f'<section class="reading-period"><h3 class="basic-date">{R.lg.d(start)} – {R.lg.d(end)} · {age}</h3>'
        # Show the strongest chart-linked themes. Prefer fresh themes on ties.
        ranked = sorted(items, key=lambda item: (-item[5], item[1] in last_shown))
        highlighted = ranked[:5]
        for fullstart, words, fullend, key, evidence, priority in highlighted:
            content += f'<p><strong>{_t(R,*_topic_title(R,key))}:</strong> {_t(R,*words)}</p>'
        last_shown = {item[1] for item in highlighted}
        content += '</section>'
    if not grouped:
        content += _p(R, ('इस अवधि के लिए कोई अलग विषय विश्वसनीय रूप से नहीं निकला।', 'No distinct timing theme could be selected for this window.'))
    out = f'<section class="basic-outlook" id="timing"><h2>{_t(R,"आगामी पाँच वर्ष","The next five years")}</h2>{content}</section>'
    return out

def _partner_reading(R):
    """Optional, established Ashtakoota comparison; no extra diagram or prediction."""
    if not R.partner_requested:
        return ''
    heading = _t(R,'वैकल्पिक गुण मिलान','Optional Guna Milan')
    if not R.partner:
        body = _p(R,('दोनों की आयु 18 वर्ष या उससे अधिक होने पर ही यहाँ गुण मिलान दिया जाता है।',
                     'This report provides Guna Milan only when both people are at least 18 years old.'))
    elif R.inp['gender'] == R.partner['gender']:
        body = _p(R,('अष्टकूट गुण मिलान की यह पारंपरिक पद्धति वर-कन्या की गणना के लिए परिभाषित है; इस जोड़ी का स्कोर नहीं निकाला गया।',
                     'This traditional Ashtakoota method is defined for a bride and groom; a score was not calculated for this pair.'))
    else:
        from ..guna import score, KOOTA, exceptions
        av, pv = R.c.avakahada(), R.partner['av']
        b,g = (av,pv) if R.inp['gender']=='M' else (pv,av)
        result = score(b,g)
        total = result['total']
        body = _p(R,(f'दोनों जन्म-विवरण से किए गए पारंपरिक अष्टकूट मिलान में {total:g} / 36 गुण मिले हैं।',
                     f'The traditional Ashtakoota comparison of the two birth details gives {total:g} out of 36 points.'))
        hi = ' · '.join(f'{hi} {result[k]:g}/{mx}' for k,hi,en,mx in KOOTA)
        en = ' · '.join(f'{en} {result[k]:g}/{mx}' for k,hi,en,mx in KOOTA)
        body += _p(R,(hi,en))
        for note in exceptions(b,g,result):
            body += _p(R,note)
        body += _p(R,('ये अंक किसी रिश्ते की सफलता, असफलता, स्वास्थ्य या संतान का निर्णय नहीं करते। वास्तविक व्यवहार, आपसी सम्मान, सहमति और साझा उम्मीदें अधिक महत्वपूर्ण हैं।',
                      'This score cannot establish relationship success or failure, health, or parenthood. Actual behaviour, mutual respect, consent and shared expectations are more important.'))
    return f'<section class="reading-chapter" id="partner-comparison"><h2>{heading}</h2>{body}</section>'

def _method_note(R):
    """Concise reproducible settings and verification; never duplicate chart tables."""
    from ..trust import settings_rows, sensitivity, sensitivity_text
    labels = ('Planetary calculation','Time zone used','Ayanamsa (sidereal zodiac offset)',
              'House system','Rahu and Ketu','Dasha year')
    selected = [(hi,en,vhi,ven) for hi,en,vhi,ven in settings_rows(R.c) if en in labels]
    hi_text = ' · '.join(f'{hi}: {vhi}' for hi,en,vhi,ven in selected)
    en_text = ' · '.join(f'{en}: {ven}' for hi,en,vhi,ven in selected)
    body = _p(R,(hi_text,en_text))
    differences = getattr(R.c, 'position_discrepancies', None)
    if differences is None:
        body += _p(R, ('दूसरी गणना का मिलान उपलब्ध नहीं था।','A second calculation comparison was unavailable.'))
    elif differences:
        body += _p(R, ('कुछ ग्रह-स्थितियों के मिलान में अंतर मिला है। जन्म-समय और गणना के मान जाँचें।',
                       'The comparison found differences in some chart positions. Review the birth time and settings.'))
    else:
        body += _p(R, ('लग्न और सभी नौ ग्रह-बिंदुओं का मिलान समान राशि में और निर्धारित अंश-सीमा के भीतर हुआ। दोनों गणनाएँ Swiss Ephemeris पर आधारित हैं। यह घटनाओं की भविष्यवाणी का प्रमाण नहीं है।',
                       'The ascendant and all nine chart bodies matched signs and passed the stated longitude tolerances of a second calculation path. Both use Swiss Ephemeris. This is not evidence of event-prediction accuracy.'))
    note = sensitivity_text(sensitivity(R.c))
    if note: body += _p(R,note)
    return f'<section class="basic-method" id="calculation-notes"><h2>{_t(R,"गणना के बारे में","Calculation notes")}</h2>{body}</section>'

def build_basic(inp, L='en', now=None, computed=None, pages=None, *, preview=False):
    from .merge import V6_COLOURS, V6_PRINT_CSS, V6_TYPE_CSS, customer_words
    R = _prepare(inp,L,now,computed)
    body = _cover(R)
    if not preview:
        from ..books.plain_reading import plain_topic
        keys = _keys(R)
        topics = [(key, plain_topic(R.F,key,now=R.NOW,marital_status=_status(R))) for key in keys]
        body += render_birth_charts(R.c,R.lg.L,child=R.F.child) + _intro(R,False)
        seen = set()
        body += ''.join(_chapter(R, key, data, seen) for key, data in topics)
        body += _partner_reading(R) + _outlook(R, topics) + _method_note(R)
    else:
        body += _intro(R,True)
    out = _shell(R, body)
    for pattern, col in V6_COLOURS:
        out = re.sub(pattern, col, out, flags=re.I)
    out = customer_words(out)
    out = out.replace('</head>', f'<style>{V6_PRINT_CSS}{V6_TYPE_CSS}{READING_CSS}{BIRTH_CHART_CSS}</style></head>', 1)
    return out, R
