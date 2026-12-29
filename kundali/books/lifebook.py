"""The Life Book: for someone going through a hard time.

Order of the book: what is happening now and why → when it eases → each problem answered plainly → the next
12 months → who you are → your numbers → simple practices → your check of past years.
One small birth chart, no tables of degrees, no jargon unless explained in the same line."""
from ..log import skipped as _skipped
import html as _h
import json
from . import texts as X
from .numerology import numerology, NUM, PYEAR, rel_text, PLANET, numerology_plus, personal_month, LOSHU_ROWS, PLANE_TXT, MISSING_TXT, PMONTH
from .style import page
from .reading import X_PL
from . import lifebook_guide as G

Q = G.QUESTIONS
ORDER = ['career', 'money', 'marriage', 'education', 'children', 'family', 'property', 'foreign', 'health', 'mind', 'conflict']
CONF = {'high': ('स्पष्ट', 'stronger indication'), 'medium': ('संभावित', 'moderate indication'), 'low': ('संभव', 'weaker indication')}


def _ord_en(n): return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def _pair_line(R, md, ad):
    """One plain sentence on how the running sub-period planet works with its main-period planet."""
    if md == ad:
        return ('यह मुख्य दशा के ग्रह की अपनी उप-दशा है, इसलिए उस ग्रह का असर इन महीनों में सबसे साफ़ दिखता है।',
                'This is the main-period planet’s own sub-period, so its effects show most clearly in these months.')
    d, f = R.link(md, ad)
    if d in (1, 4, 5, 7, 9, 10, 11):
        hi = f'दोनों ग्रहों का तालमेल अच्छा है: {X_PL(ad)[0]}, {X_PL(md)[0]} से गिनकर {d}वें स्थान पर है, जो साथ देने वाला स्थान है'
        en = f'The two planets work well together: {ad} sits in the {_ord_en(d)} place counted from {md}, a supportive position'
    elif d in (6, 8, 12):
        hi = f'दोनों ग्रह अलग-अलग दिशा में खींचते हैं: {X_PL(ad)[0]}, {X_PL(md)[0]} से गिनकर {d}वें स्थान पर है, इसलिए इस दौर में अधिक धीरज चाहिए'
        en = f'The two planets pull in different directions: {ad} sits in the {_ord_en(d)} place counted from {md}, so this stretch asks for more patience'
    else:
        hi = f'{X_PL(ad)[0]}, {X_PL(md)[0]} से गिनकर {d}वें स्थान पर है, जो न बहुत सहायक है न कठिन'
        en = f'{ad} sits in the {_ord_en(d)} place counted from {md}, neither especially helpful nor hard'
    bad = d in (6, 8, 12)
    mh, ah = X_PL(md)[0], X_PL(ad)[0]
    if f == 1:
        tail = (f'; पर {mh} {ah} को मित्र मानता है, इससे कठिनाई कुछ कम होती है।', f', though {md} counts {ad} as a friend, which softens it.') if bad \
            else (f'; और {mh} {ah} को मित्र मानता है।', f', and {md} counts {ad} as a friend.')
    elif f == -1:
        tail = (f'; और {mh} {ah} को शत्रु मानता है।', f', and {md} counts {ad} as an enemy.') if bad \
            else (f'; पर {mh} {ah} को शत्रु मानता है।', f', though {md} counts {ad} as an enemy.')
    else:
        tail = ('।', '.')
    return hi + tail[0], en + tail[1]


def _x(s): return _h.escape(str(s), quote=False)


def render(inp, L, now, E, F, R, *, preview=False):
    from ..v7.report_v7 import Lang
    from ..v7.lifebook import LAGNA_EN, LAGNA_HI
    from ..disclaimer import DISC_EN, DISC_HI, CONSULT
    is_hl = L == 'hl'
    lg = Lang('hi' if is_hl else L); T, P = lg.t, lg.p
    nm_en = inp['name_en']; nm_hi = inp.get('name_hi') or nm_en
    name = _x(nm_en if L == 'en' else T(nm_hi, nm_en))
    birth = E['birth']; life = E.get('life') or {}
    married = life.get('marital') == 'married'

    def ym(d): return lg.ym(d) if d else ''
    def rng(a, b): return f'{ym(a)} – {ym(b)}' if (a.year, a.month) != (b.year, b.month) else ym(a)
    def pill(level): return f'<span class="pill lv-{level.replace(" ", "-")}">{T(*X.LEVEL[level])}</span>'
    def tpill(t): return f'<span class="pill t-{t}">{T(*X.TONE[t])}</span>'
    def S(key, th, te, body): return f'<div class="sec" id="{key}"><h2 class="h">{T(th, te)}</h2>{body}</div>'
    def ul(items, cls=''): return f'<ul class="{cls}">' + ''.join(f'<li>{P(*i)}</li>' for i in items) + '</ul>' if items else ''

    hard = R.hard(); cur = R.current()
    md = cur[0] if cur else None; ad = cur[1] if len(cur) > 1 else None
    areas = {a['key']: a for a in R.all_areas()}
    rank = sorted((a for a in areas.values() if a['key'] in (('education',) if F.child else ('money', 'career', 'marriage', 'property', 'conflict', 'education', 'foreign'))),
                  key=lambda a: a['score'])
    worst = [a for a in rank if a['level'] in ('hard', 'weak')][:3]
    best = [a for a in rank[::-1] if a['level'] in ('very strong', 'strong')][:3]

    # ---------------------------------------------------------------- cover (free)
    place = inp.get('place_short_en') or inp.get('place_en', '')
    place_hi = inp.get('place_short_hi') or place
    cover = (f'<div class="v7cover"><div class="cover"><div class="brand">kundali.lifebook</div>'
             f'<h1>{T("जीवन-पुस्तक", "Life Book")}</h1><div class="who">{name}</div>'
             f'<div class="meta">{lg.d(birth)} · {birth.hour:02d}:{birth.minute:02d} · {_x(T(place_hi, place))}</div>'
             f'<p class="line">{P("यह पुस्तक आपकी कुंडली के पारंपरिक संकेत, समय-काल और जीवन के मुख्य सवाल सरल भाषा में समझाती है। गणना की तिथियाँ निश्चित हो सकती हैं, लेकिन भविष्य की घटनाएँ नहीं।", "This book explains traditional chart indications, calculated periods and everyday life questions in plain words. Calculated dates do not guarantee future events.")}</p>'
             f'</div></div>')

    # ---------------------------------------------------------------- one page: your life right now (free)
    lvl = hard['level']
    until = hard.get('until')
    level_copy = {
        0: ('कोई प्रमुख कठिन संकेत नहीं', 'No major difficult indication'),
        1: ('कुछ कठिन पारंपरिक संकेत', 'Some difficult indications'),
        2: ('कई कठिन पारंपरिक संकेत', 'Several difficult indications'),
    }
    hc = (f'<div class="hardcard l{lvl}"><div class="small">{T("वर्तमान गणना", "Current traditional reading")}</div>'
          f'<div class="big">{T(*level_copy[lvl])}</div><p>{P("यह ज्योतिषीय नियमों से निकला संकेत है, आपकी परिस्थिति या मन की दशा का आकलन नहीं।", "This is a rule-based astrological indication, not an assessment of your circumstances or feelings.")}</p>'
          + (f'<p class="until">{T("अगली संभावित बदलाव की अवधि: ", "Next possible shift in themes: ")}{ym(until)}</p>' if until else '') + '</div>')
    tops = (f'<div class="grid2"><div class="card"><h3>{T("आपकी कुंडली के मज़बूत पक्ष", "Strongest parts of your chart")}</h3><ul>'
            + (''.join(f'<li>{T(*a["title"])} {pill(a["level"])}</li>' for a in best) or f'<li>{T("कोई पक्ष बहुत मज़बूत नहीं; कई पक्ष मिले-जुले हैं।", "No area stands out as strong; many are mixed.")}</li>') + '</ul></div>'
            f'<div class="card"><h3>{T("जहाँ सबसे अधिक संघर्ष है", "Where the chart shows most struggle")}</h3><ul>'
            + (''.join(f'<li>{T(*a["title"])} {pill(a["level"])}</li>' for a in worst) or f'<li>{T("दूसरों की तुलना में कोई पक्ष कमज़ोर या कठिन नहीं।", "No area in this comparison is marked weak or hard.")}</li>') + '</ul></div></div>')
    nxt = next((p for p in R.periods_ahead(10) if p[1] > E['now'] and p[3] == 'good'), None)
    nxt_line = (P(f'अगला अच्छा दौर: {X_PL(nxt[0])[0]} की उप-दशा, {rng(nxt[1], nxt[2])}।', f'Next favourable stretch: the {nxt[0]} sub-period, {rng(nxt[1], nxt[2])}.')
                if nxt else P('अगले दस वर्षों में इस गणना में कोई उप-दशा विशेष अनुकूल नहीं मानी गई है। इसका अर्थ अवसरों का न होना नहीं है।', 'This calculation does not rate a sub-period as strongly favourable in the next ten years. That does not rule out opportunities.'))
    if F.child:
        tops = f'<div class="card"><h3>{T("बच्चे के लिए देखभाल", "Supporting a child")}</h3><p>{P("इस उम्र में बच्चे की अपनी रुचि, खेल, सीखना और विकास सबसे ज़रूरी हैं। कुंडली के अंक या ग्रह-काल बच्चे की क्षमता, खुशी या भविष्य तय नहीं करते।", "At this age, the child’s interests, play, learning and development matter most. Chart scores and planetary periods do not determine their ability, happiness or future.")}</p></div>'
        hc = nxt_line = ''
    # strengths first: the first thing a reader sees is what the chart gives them, then the present pressure
    glance = S('glance', 'एक पृष्ठ में: अभी आपका जीवन', 'On one page: your life right now', tops + hc + f'<p class="note">{nxt_line}</p>')

    # ---------------------------------------------------------------- birth details (free)
    rect = E.get('rect') or {}
    if rect.get('done') and rect.get('offset'):
        bt = P(f'आपकी बताई घटनाओं से जन्म-समय की जाँच की गई: इस पुस्तक में {E["used"]:%H:%M} का समय प्रयोग हुआ है ({rect["offset"]:+d} मिनट)।',
               f'Your birth time was checked against the life events you entered: this book uses {E["used"]:%H:%M} ({rect["offset"]:+d} minutes).')
    elif inp.get('time_sure'):
        bt = P('आपने बताया कि जन्म-समय रिकॉर्ड से है।', 'You said the birth time is from a record.')
    else:
        bt = P('जन्म-समय पक्का नहीं है; लग्न, भाव और समय से जुड़ी तिथियाँ बदल सकती हैं। सही रिकॉर्ड को प्राथमिकता दें।', 'The birth time is not confirmed; the rising sign, houses and period dates may change. Prioritise an accurate birth record.')
    lag = F.lag
    janma = S('janma', 'जन्म विवरण', 'Birth details',
              f'<div class="grid2"><div><p>{T("नाम", "Name")}: <b>{name}</b></p><p>{T("जन्म", "Born")}: {lg.d(birth)}, {birth.strftime("%H:%M:%S" if birth.second else "%H:%M")}, {_x(T(place_hi, place))}</p>'
              f'<p>{T("लग्न (जन्म के समय उदय राशि)", "Rising sign (ascendant)")}: <b>{lg.sg(lag)}</b><br>{T("चंद्र राशि", "Moon sign")}: <b>{lg.sg(F.ms)}</b></p>'
              f'<p class="small">{bt}</p>{_sens_line(F, P)}</div><div class="chart">{E.get("chart_svg") or ""}</div></div>')

    from ..trust import boundary_note
    edge = boundary_note(F.c)
    if edge:
        janma += f'<p class="small">{P(*edge)}</p>'
    if preview:
        title = T(f'{nm_hi} · जीवन-पुस्तक', f'{nm_en} · Life Book')
        html = page(_x(title), cover + glance + janma, 'en' if (L == 'en' or is_hl) else 'hi')
        if is_hl:
            from ..v7.authentic import hi_to_hinglish
            return hi_to_hinglish(html)
        return html

    guide = S('reader-guide', 'आपके मुख्य सवाल: पहले यहाँ पढ़ें', 'Your key questions: start here', G.summary(F, R, E, areas, T, P, lg, rng))

    # ---------------------------------------------------------------- 1. now and why
    now_b = []
    if md:
        now_b.append(f'<p>{P(f"आपके जीवन का यह बड़ा अध्याय {X_PL(md[0])[0]} की मुख्य दशा है ({rng(md[1], md[2])})। इस दौर में {X.PERIOD_THEME[md[0]][0]}", f"The current calculated main period of {md[0]} ({rng(md[1], md[2])}). Traditional themes: {X.PERIOD_THEME[md[0]][1]}")} {tpill(md[3])}</p>')
        ar = R.areas_of(md[0])
        if ar and not F.child: now_b.append(f'<p>{P("यह दशा जीवन के इन हिस्सों को सक्रिय करती है: " + ", ".join(a[0] for a in ar) + "।", "This period switches on these parts of life: " + ", ".join(a[1] for a in ar) + ".")}</p>')
    if ad:
        now_b.append(f'<p>{P(f"उसके भीतर अभी {X_PL(ad[0])[0]} की उप-दशा चल रही है ({rng(ad[1], ad[2])}): {X.PERIOD_THEME[ad[0]][0]}", f"Inside it, the sub-period of {ad[0]} is running ({rng(ad[1], ad[2])}): {X.PERIOD_THEME[ad[0]][1]}")} {tpill(ad[3])}</p>')
        if md: now_b.append(f'<p>{P(*_pair_line(R, md[0], ad[0]))}</p>')
    if F.child:
        now_b.append(f'<p>{P("बच्चे के ग्रह-काल गणितीय कैलेंडर हैं, विकास या भविष्य की घटनाओं का माप नहीं।", "A child’s planetary periods form a calculated calendar, not a measure of development or future events.")}</p>')
    elif hard['reasons']:
        now_b.append(f'<h3>{T("इस अवधि के पारंपरिक संकेत", "Themes behind the period")}</h3>' + ul(hard['reasons']))
    else:
        now_b.append(f'<p>{P("इस गणना की पारंपरिक पद्धति में अभी कोई बड़ा कठिन कारक चिह्नित नहीं हुआ।", "The report has not flagged a major difficult factor in its traditional scoring model.")}</p>')
    if F.child:
        now_b = [f'<p>{P("बच्चे की वर्तमान दशा की गणितीय तिथियाँ ऊपर हैं। इन्हें अच्छे-बुरे भविष्य का संकेत न मानें।", "The calculated dates of the child’s current periods are above. Do not treat them as good or bad forecasts.")}</p>']
    sat = R.saturn()
    if sat and sat.get('kind') != 'sade' and sat.get('next'):
        a, b = sat['next']
        now_b.append(f'<p class="small">{P(f"शनि की साढ़ेसाती का अगला गणितीय कालखंड: {rng(a, b)}।", f"Next calculated Sade Sati interval (pauses are possible): {rng(a, b)}.")}</p>')
    s1 = S('now', 'वर्तमान ग्रह-काल और उनका अर्थ', 'Current planetary periods and their meaning', ''.join(now_b))

    # ---------------------------------------------------------------- 2. when it gets better
    rows = []
    for p, a, b, tone, sc, m in R.periods_ahead(10, with_main=True):
        isnow = a <= E['now'] < b
        who = T(f'{X_PL(m)[0]} – {X_PL(p)[0]}', f'{m} – {p}') if m != p else T(*X_PL(p))
        detail_cols = '' if F.child else f'<td>{tpill(tone)}</td><td>{P(*X.PERIOD_THEME[p])}</td>'
        rows.append(f'<tr class="{"now" if isnow else ""}"><td>{rng(a, b)}</td><td>{who}</td>{detail_cols}</tr>')
    detail_heads = '' if F.child else f'<th>{T("पारंपरिक संकेत", "Traditional rating")}</th><th>{T("विषय", "Theme")}</th>'
    tl = (f'<table class="t"><thead><tr><th>{T("कब", "When")}</th><th>{T("ग्रह", "Planet")}</th>{detail_heads}</tr></thead>'
          f'<tbody>{"".join(rows)}</tbody></table>')
    yrs = [y for y in (E.get('years') or []) if y['end'] > E['now']][:6]
    yg = {'strong': ('अच्छा', 'Good'), 'average': ('सामान्य', 'Average'), 'weak': ('कठिन', 'Hard')}
    ytab = ''
    if yrs and not F.child:
        ytab = (f'<h3>{T("जन्मदिन से जन्मदिन: अगले वर्ष", "Birthday to birthday: the next years")}</h3><table class="t"><tbody>'
                + ''.join(f'<tr class="{"now" if y.get("now") else ""}"><td>{lg.d(y["start"])} – {lg.d(y["end"])}</td><td><span class="pill m-{(y.get("g") or {}).get("grade", "average")}">{T(*yg.get((y.get("g") or {}).get("grade", "average"), yg["average"]))}</span></td></tr>' for y in yrs)
                + '</tbody></table>')
    ics = f'<p><a class="icsbtn" href="#" data-kv3="ics">{T("मुख्य तिथियाँ कैलेंडर में डाउनलोड करें", "Download a calendar of the key dates")}</a></p>'
    if F.child:
        ics = ''
    s2 = S('ahead', 'अगले दस वर्ष: ग्रह-काल', 'The next ten years: planetary periods',
           f'<p>{P("नीचे हर उप-दशा है: मुख्य दशा और उप-दशा के ग्रह, आपकी कुंडली के लिए वह कैसी है, और उसमें क्या आगे आता है। कैसी है, यह दोनों ग्रहों को साथ पढ़कर तय होता है: उप-दशा का ग्रह मुख्य दशा के ग्रह से किस स्थान पर है, और दोनों मित्र हैं या नहीं। हरा = अनुकूल, पीला = मिला-जुला, लाल = कठिन।", "Below is every sub-period: the main-period and sub-period planets, how it tends to feel for your chart, and what it brings forward. How it feels comes from reading the two planets together: where the sub-period planet sits counted from the main-period planet, and whether the two are friends. Green = favourable indication, yellow = mixed, red = difficult. These are traditional ratings, not predictions of outcomes.")}</p>'
           + tl + ytab + ics)

    if F.child:
        s2 = S('ahead', 'अगले दस वर्ष: ग्रह-काल', 'The next ten years: planetary periods',
               f'<p>{P("नीचे मुख्य दशा और उप-दशा के गणितीय समय हैं। बच्चे के भविष्य या क्षमता पर कोई अनुमान नहीं लगाया गया है।", "Below are calculated main and sub-periods. No prediction is made about a child’s future or abilities.")}</p>' + tl)

    # ---------------------------------------------------------------- 3. your questions answered
    qa = [f'<p>{P("हर विषय में पारंपरिक संकेत, कुंडली की गणना, जहाँ उचित हो समय-काल और एक व्यावहारिक कदम है। ये विचार करने के संकेत हैं, वादे नहीं।", "Each topic explains the traditional reading, its chart detail, calculated periods where relevant, and a practical step. These are prompts for reflection, not promises.")}</p>']
    for key in ORDER:
        if F.child and key not in ('education', 'family', 'health', 'mind'):
            qa.append(f'<div class="card" id="q-{key}"><h3>{T(*Q[key])}</h3><p>{P("वयस्क होने पर विचार करें।", "Revisit in adulthood.")}</p></div>')
            continue
        if F.child and key == 'family':
            qa.append(f'<div class="card" id="q-family"><h3>{T("परिवार का सहयोग", "Family support")}</h3><p>{P(*G.TOPICS["family"][3:])}</p><p class="small">{G.anchor(F,"family",T,P)}</p></div>')
            continue
        if F.child and key == 'education':
            qa.append(f'<div class="card" id="q-education"><h3>{T(*Q["education"])}</h3><p>{P("बच्चे की रुचि को खेल, पढ़ने, चित्र, संगीत और गतिविधियों में समझें। तुलना करने या भविष्य की नौकरी तय करने के बजाय प्रयास को सराहें।", "Explore a child’s interests through play, reading, art, music and activities. Praise effort rather than comparing the child or deciding a future profession.")}</p><p class="small">{G.anchor(F,"education",T,P)}</p></div>')
            continue
        if key == 'family':
            blocks = [f'<p>{P("परिवार के रिश्तों पर विचार करें; कुंडली माता-पिता, भाई-बहन के स्वास्थ्य या जीवन की घटनाएँ तय नहीं करती।", "Use these family themes for reflection; a chart cannot determine relatives’ health or life events.")}</p>']
            for fk, h in (('mother', 4), ('father', 9), ('siblings', 3)):
                a = areas[fk]
                pl = F.lord(h); where = F.h_of(pl)
                action = {
                    'mother': ('रिश्ते में समय और सम्मान के लिए जगह बनाएँ।', 'Make space for time and respect in the relationship.'),
                    'father': ('बातचीत खुली रखें और ज़रूरत पर भरोसेमंद सहयोग लें।', 'Keep communication open and seek trusted support as needed.'),
                    'siblings': ('संपत्ति और पैसे के फैसले में लिखित सहमति और निष्पक्षता रखें।', 'Use written agreements and fairness in property or money decisions.'),
                }[fk]
                blocks.append(f'<h3>{T(*a["title"])}</h3><p class="small">{P(f"{h}वें भाव का स्वामी {X_PL(pl)[0]} {where}वें भाव में है।", f"House {h} is ruled by {pl}, placed in house {where}.")}</p><p>{P(*action)}</p>')
            qa.append(f'<div class="card" id="q-family"><h3>{T(*Q["family"])}</h3>{"".join(blocks)}</div>')
            continue
        a = areas[key]
        if key in ('health', 'mind', 'children'):
            _, _, _, action_hi, action_en = G.TOPICS[key]
            if F.child and key == 'health':
                action_hi, action_en = 'बच्चे की उम्र के अनुसार दिनचर्या और नियमित देखभाल रखें। सेहत के सवाल बाल-चिकित्सक से पूछें।', 'Support age-appropriate routines and routine care; ask a paediatrician about health questions.'
            elif F.child and key == 'mind':
                action_hi, action_en = 'बच्चे को सुरक्षित माहौल और अपनी बातें कहने का मौका दें। चिंता होने पर योग्य बाल-विशेषज्ञ से सलाह लें।', 'Offer a safe environment and space to express feelings; seek qualified child-specialist support for concerns.'
            heading = T('कुंडली की गणना', 'Calculated chart detail')
            if key == 'children':
                limitation = P('संतान का होना, संख्या, समय, लिंग, स्वास्थ्य या भविष्य कुंडली से तय नहीं किया जा सकता। यह विषय परंपरा में देखभाल और पारिवारिक ज़िम्मेदारियों से जुड़ा है।', 'A chart cannot reliably determine whether, when or how many children you will have, their sex, health or future. In tradition this topic is associated with nurturing and family responsibility.')
            elif key == 'health':
                limitation = P('ग्रहों की स्थिति से बीमारी, स्वास्थ्य का स्तर, शरीर के जोखिम या इलाज का समय नहीं जाना जा सकता। स्वास्थ्य से जुड़ी चिंता पर डॉक्टर की सलाह लें।', 'Planetary positions cannot determine disease, health status, vulnerable organs or the timing of treatment. Speak to a clinician about health concerns.')
            else:
                limitation = P('कुंडली भावनात्मक स्वास्थ्य या मानसिक बीमारी का निदान नहीं करती। अनुभव और परिस्थिति हर व्यक्ति के अलग होते हैं।', 'A chart cannot diagnose emotional or mental health. Circumstances and experiences differ from person to person.')
            body = (f'<p class="answer">{limitation}</p><h3>{heading}</h3><p>{G.anchor(F,key,T,P)}</p>'
                    f'<div class="do"><b>{T("व्यावहारिक कदम", "Practical step")}</b>{P(action_hi,action_en)}</div>')
            qa.append(f'<div class="card" id="q-{key}"><h3>{T(*Q[key])}</h3>{body}</div>')
            continue
        nx = a['next'][:3]
        when = ''
        if nx:
            lab = (T('रिश्ते के विषय से जुड़ी अवधियाँ', 'Periods linked to relationship themes') if key == 'marriage' and married else T('गणना में ध्यान देने योग्य समय', 'Periods highlighted by this model'))
            if key in ('conflict',): lab = T('तंगी और दबाव के समय', 'Lean, high-pressure times')
            when += f'<p><b>{lab}:</b> ' + '; '.join(f'{rng(w["start"], w["end"])} ({T(*CONF.get(w.get("conf"), CONF["low"]))})' for w in nx) + '</p>'
        per = [x for x in a.get('periods') or [] if x[2] > E['now']][:4]
        if per:
            when += (f'<p><b>{T("जो दशाएँ इस पक्ष को सक्रिय करती हैं", "Periods linked to this area")}:</b> '
                     + '; '.join(f'{T(*X_PL(p))} {rng(a_, b_)} {tpill(t)}' for p, a_, b_, t in per) + '</p>')
        if not when and X.AREA[key]['win']:
            when = f'<p>{P("अगले दस वर्षों की गणना में कोई खास अवधि चिह्नित नहीं हुई। इसका अर्थ यह नहीं कि जीवन में घटना नहीं हो सकती।", "No specific interval is highlighted here by the ten-year timing model. It cannot rule out a real-life event.")}</p>'
        if when: when = f'<h3>{T("कब", "When")}</h3>' + when
        label = G.LEVEL_TEXT.get(a['level'], G.LEVEL_TEXT['mixed'])
        body = (f'<p class="answer"><b>{T("पारंपरिक संकेत", "Traditional indication")}:</b> {T(*label)}.</p>'
                + f'<p class="verdict">{G.anchor(F, key, T, P)}</p>'
                f'<h3>{T("कुंडली में कारण", "Why, in your chart")}</h3>' + ul(a['lines'], 'why') + when)
        if key in G.TOPICS:
            action = G.TOPICS[key][3:]
            body += f'<div class="do"><b>{T("व्यावहारिक कदम", "Practical step")}</b>{P(*action)}</div>'
        qa.append(f'<div class="card" id="q-{key}"><h3>{T(*Q[key])}</h3>{body}</div>')
    try:
        from ..v7.authentic import partner_match_block
        if not F.child and (E.get('tech') or {}).get('match'): qa.append(partner_match_block(E['tech']['match'], P, T))
    except Exception:
        _skipped()
        pass
    s3 = S('answers', 'आपके प्रश्न, सीधे उत्तर', 'Your questions, plain answers', ''.join(qa))

    # ---------------------------------------------------------------- 4. next 12 months
    ms = R.months(12)
    cells = []
    tip_n = {}
    for m in ms:
        g = m.get('grade', 'average')
        tip_n[g] = tip_n.get(g, -1) + 1
        lord = m.get('lord')
        th = X.MONTH_LORD.get(lord)
        if F.child:
            cells.append(f'<div class="m"><b>{ym(m["start"])}</b><p class="small">{T("काल का ग्रह", "Period planet")}: {T(*X_PL(lord)) if lord else "—"}</p></div>')
            continue
        cells.append(f'<div class="m"><b>{ym(m["start"])}</b><span class="pill m-{g}">{T(*X.MONTH_GRADE.get(g, X.MONTH_GRADE["average"]))}</span>'
                     + (f'<p class="small"><b>{T(*X_PL(lord))}:</b> {P(*th)}</p>' if th else '')
                     + f'<p class="small">{P(*X.pick(X.MONTH_TIP.get(g, X.MONTH_TIP["average"]), tip_n[g]))}</p></div>')
    muh = E.get('muh') or {}
    s4 = S('months', 'अगले 12 महीने', 'The next 12 months',
           f'<p>{P("हर महीना आपके जन्मदिन-वर्ष के हिसाब से है (महीना जन्म-तिथि से शुरू होता है)।", "Each month is counted from your birthday-year (a month starts on your birth date).")}</p>'
           f'<div class="months">{"".join(cells)}</div>')

    if F.child:
        s4 = S('months', 'अगले 12 महीने', 'The next 12 months',
               f'<p>{P("यह गणितीय माह-क्रम है। हर महीने बच्चे की रुचि, आराम, पढ़ाई और खेल के लिए जगह दें।", "This is the calculated month sequence. Make room for interests, rest, learning and play each month.")}</p><div class="months">{"".join(cells)}</div>')

    # ---------------------------------------------------------------- 5. who you are
    self_a = areas['self']
    you = [f'<p>{P(LAGNA_HI.get(lag, ""), LAGNA_EN.get(lag, ""))}</p>', f'<p class="verdict">{pill(self_a["level"])} {P(*self_a["verdict"])}</p>', ul(self_a['lines'], 'why')]
    you.append(f'<p>{P("याद रखें: कुंडली प्रवृत्ति बताती है। आपके फैसले, मेहनत और आदतें उसी प्रवृत्ति को आकार देते हैं।", "Remember: the chart shows tendencies. Your decisions, effort and habits shape them.")}</p>')
    from ..career import find as _career, render as _career_html
    from .numerology import mulank as _mul
    if F.child:
        you = [f'<p>{P("इस उम्र में बच्चे को किसी निश्चित स्वभाव या प्रतिभा के लेबल में न बाँधें। उसकी रुचि, प्रयास और विकास को समय दें।", "Do not give a child a fixed personality or talent label. Allow their interests, effort and development to unfold.")}</p>']
    else:
        you.append(f'<h3>{T("आपके लिए उपयुक्त काम", "Work that suits you")}</h3>' + _career_html(_career(F.c, _mul(birth.date() if hasattr(birth, "date") else birth)), T, P))
    s5 = S('you', 'आप कौन हैं', 'Who you are', ''.join(you))

    # ---------------------------------------------------------------- 6. numbers
    nmr = numerology(birth, nm_en, F.LL, F, E['now'])
    nmr.update(numerology_plus(birth, nm_en, inp.get('called_name')))
    nmr['month_now'] = personal_month(birth.date() if hasattr(birth, 'date') else birth, E['now'].year, E['now'].month)
    s_patterns = S('patterns', 'योग, दोष और क्या करें', 'Yogas, doshas and what to do', G.patterns(F, T, P))
    number_body = numbers_block(nmr, T, P, lg) if not F.child else (
        f'<p>{P("जन्मांक और भाग्यांक केवल अंक-ज्योतिष की गणना हैं, बच्चे की योग्यता या भविष्य का आकलन नहीं।", "The birth number and life-path number are numerology calculations only, not measures of a child’s ability or future.")}</p>'
        f'<p>{T("मूलांक", "Birth number")}: {nmr["mulank"]} · {T("भाग्यांक", "Life-path number")}: {nmr["bhagyank"]}</p>')
    s6 = S('numbers', 'आपके अंक (अंक-ज्योतिष)', 'Your numbers (numerology)', number_body)

    # ---------------------------------------------------------------- 7. practices
    pls = []
    for c in cur[:2]:
        if c[3] != 'good' and c[0] not in pls: pls.append(c[0])
    weak = sorted(['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn'], key=R.strong)
    for p in weak:
        if len(pls) >= 3: break
        if p not in pls: pls.append(p)
    pr = [f'<p>{P("ये अभ्यास मुफ़्त या बहुत सस्ते हैं। ये इलाज, कानूनी या आर्थिक सलाह की जगह नहीं लेते। जो मन को शांत करे, वही अपनाएँ।", "These practices are free or very cheap. They do not replace medical, legal or financial advice. Keep the ones that calm you.")}</p>']
    for i, p in enumerate(pls[:3], 1):
        why = (T('अभी चल रही दशा का ग्रह', 'planet of the current period') if any(c[0] == p for c in cur[:2]) else T('आपकी कुंडली का कमज़ोर ग्रह', 'a weak planet in your chart'))
        pr.append(f'<div class="card"><h3>{T(*X_PL(p))} · <span class="small">{why}</span></h3><p>{P(*X.REMEDY[p])}</p></div>')
    pr.append(f'<p class="note">{P("रत्न: यह पुस्तक कोई रत्न नहीं सुझाती। रत्न पहनने से ग्रहों के प्रभाव या जीवन की घटनाएँ बदलती हैं, इसका वैज्ञानिक प्रमाण नहीं है।", "Gemstones: this book does not recommend one. There is no scientific evidence that wearing gemstones changes planetary effects or life events.")}</p>')
    if F.child:
        pr = [f'<p>{P("बच्चे के लिए खेल, पर्याप्त आराम, पढ़ने का समय और स्नेहपूर्ण देखभाल सबसे ज़रूरी हैं। कोई रत्न या खर्चीला उपाय ज़रूरी नहीं है।", "Play, good rest, learning time and caring relationships matter most for a child. No gemstone or costly remedy is needed.")}</p>']
    s7 = S('practices', 'सादे अभ्यास', 'Simple practices', ''.join(pr))

    # ---------------------------------------------------------------- 8. what felt true + past check (kept from the earlier Life Book)
    s8 = S('feedback', 'क्या सच लगा', 'What felt true', _ticks(E, T, P) if not F.child else f'<p>{P("बच्चे के लिए जीवन की घटनाओं का मिलान नहीं दिखाया जाता।", "Life-event matching is not displayed for a child.")}</p>')
    try:
        from ..v7.appendix import render_verify
        s9 = S('verify', 'बीते वर्षों की जाँच', 'A check of past years', render_verify(lg, E['allw'], (E.get('tech') or {}).get('failed') or [], E['now']) if not F.child else f'<p>{P("इस उम्र में घटना-मिलान की जगह जन्म विवरण और रिकॉर्ड की जाँच करें।", "At this age, check the birth details against records rather than matching life events.")}</p>')
    except Exception:
        _skipped()
        s9 = ''

    meth = (f'<p>{P("यह पुस्तक आपके जन्म विवरण, गणना की सेटिंग, दर्ज घटनाओं और आज की तारीख के आधार पर तय नियमों से बनती है। ग्रह-स्थिति स्विस एफेमेरिस से (ऊपर दिए गए अयनांश, पूर्ण-राशि भाव) निकाली गई है; दशा विंशोत्तरी है।", "This book uses calculation rules, your birth details, your settings, the events you enter and the date of the reading. Planet positions come from the Swiss Ephemeris (ayanamsa as listed above, whole-sign houses); periods are Vimshottari.")}</p>'
            f'<p>{P("हर पक्ष का स्तर आपकी कुंडली की तुलना हज़ारों कुंडलियों के सामान्य स्तर से करके तय होता है, इसलिए \"मज़बूत\" और \"कठिन\" सचमुच अलग-अलग कुंडलियों में अलग आते हैं।", "Each area’s level compares your chart with the usual range across many charts, so \"strong\" and \"hard\" genuinely differ from person to person.")}</p>'
            f'<p>{P(CONSULT[0], CONSULT[1])}</p><p class="small">{P(DISC_HI, DISC_EN)}</p><p class="small">© kundali.lifebook</p>')
    from ..trust import settings_html, sensitivity, sensitivity_text
    sens = sensitivity_text(sensitivity(F.c))
    meth = (f'<h3>{T("गणना की सेटिंग", "Calculation settings")}</h3>' + settings_html(F.c, T, P, E.get('opts'))
            + (f'<p class="small">{P(*sens)}</p>' if sens else '') + meth)
    s10 = S('method', 'यह पुस्तक कैसे बनी', 'How this book was made', meth)

    glossary = S('glossary', 'आसान शब्दों में ज्योतिष', 'Astrology terms in plain words', G.glossary(T, P))

    toc_items = [('reader-guide', ('मुख्य सवाल', 'Start here: key questions')), ('now', ('अभी क्या चल रहा है', 'What is happening now')), ('ahead', ('अगले दस वर्ष', 'The next ten years')),
                 ('answers', ('आपके प्रश्न', 'Your questions')), ('months', ('अगले 12 महीने', 'The next 12 months')), ('you', ('आप कौन हैं', 'Who you are')),
                 ('patterns', ('योग और दोष', 'Yogas and doshas')), ('numbers', ('आपके अंक', 'Your numbers')), ('practices', ('सादे अभ्यास', 'Simple practices')), ('feedback', ('क्या सच लगा', 'What felt true')),
                 ('verify', ('बीते वर्षों की जाँच', 'A check of past years')), ('glossary', ('सरल शब्दावली', 'Plain-language glossary')), ('method', ('यह पुस्तक कैसे बनी', 'How this book was made'))]
    toc = f'<div class="sec toc"><h3>{T("इस पुस्तक में", "In this book")}</h3><ol>' + ''.join(f'<li><a href="#{k}">{T(*t)}</a></li>' for k, t in toc_items) + '</ol></div>'

    body = cover + glance + janma + toc + guide + s1 + s2 + s3 + s4 + s5 + s_patterns + s6 + s7 + s8 + s9 + glossary + s10
    data = {"name": nm_en, "years": [int(y["start"].year) for y in yrs]}
    body += f'<div id="v7data" hidden>{_x(json.dumps(data, ensure_ascii=False))}</div>'
    title = T(f'{nm_hi} · जीवन-पुस्तक', f'{nm_en} · Life Book')
    html = page(_x(title), body, 'en' if (L == 'en' or is_hl) else 'hi').replace("</head>", f"<style>{G.CSS}</style></head>", 1)
    if is_hl:
        from ..v7.authentic import hi_to_hinglish
        html = hi_to_hinglish(html)
    return html



def _sens_line(F, P):
    from ..trust import sensitivity, sensitivity_text
    t = sensitivity_text(sensitivity(F.c))
    return f'<p class="small">{P(*t)}</p>' if t else ''


def numbers_block(n, T, P, lg):
    m, b, nn = n['mulank'], n['bhagyank'], n['name']
    out = [f'<div class="nums"><div><span class="n">{m}</span>{T("मूलांक (जन्म-तिथि)", "Birth number")}<br><span class="small">{T(*X_PL(PLANET[m]))}</span></div>'
           f'<div><span class="n">{b}</span>{T("भाग्यांक (पूरी जन्म-तारीख)", "Life-path number")}<br><span class="small">{T(*X_PL(PLANET[b]))}</span></div>'
           + (f'<div><span class="n">{nn}</span>{T("नामांक (नाम के अक्षर)", "Name number")}<br><span class="small">{T(*X_PL(PLANET[nn]))}</span></div>' if nn else '') + '</div>']
    d = NUM[m]
    out.append(f'<h3>{T("स्वभाव", "Nature")} ({m})</h3><p>{P(*d["nature"])}</p>'
               f'<div class="do"><b>{T("ताकत", "Strength")}</b>{P(*d["good"])}</div><div class="avoid"><b>{T("कमज़ोरी", "Weakness")}</b>{P(*d["bad"])}</div>'
               f'<p><b>{T("काम", "Work")}:</b> {P(*NUM[b]["work"])}</p><p><b>{T("धन", "Money")}:</b> {P(*NUM[b]["money"])}</p>'
               f'<p><b>{T("स्वास्थ्य", "Health")}:</b> {P("अंकों से बीमारी या शरीर के किसी अंग का जोखिम ज्ञात नहीं होता। स्वास्थ्य के लिए योग्य डॉक्टर की सलाह लें।", "Numbers cannot indicate disease or a vulnerable body part. Consult a qualified clinician about health concerns.")}</p>')
    r = rel_text(n['rel_mb'])
    out.append(f'<p>{P(f"आपका मूलांक {m} और भाग्यांक {b} {r[0]}।", f"Your birth number {m} and life-path number {b} {r[1]}.")} '
               + (P('इसलिए जो आप चाहते हैं और जो जीवन देता है, उनमें खिंचाव रहता है; धैर्य से काम लें।', 'So what you want and what life hands you can pull apart; work with patience.') if n['rel_mb'] == 'enemy' else '') + '</p>')
    if nn:
        r2 = rel_text(n['rel_mn'])
        out.append(f'<p>{P(f"नामांक {nn} आपके मूलांक से {r2[0]}।", f"Your name number {nn} and birth number {r2[1]}.")} '
                   + (P('कुछ लोग इसके लिए नाम की वर्तनी बदलते हैं; इसका कोई प्रमाण नहीं है, और यह पुस्तक इसे ज़रूरी नहीं मानती।', 'Some people change the spelling of their name for this; there is no proof it works, and this book does not see it as needed.') if n['rel_mn'] == 'enemy' else '') + '</p>')
    rl = rel_text(n.get('rel_lagna', 'neutral'))
    out.append(f'<p>{P(f"मूलांक का ग्रह और आपकी कुंडली के लग्न का स्वामी {rl[0]}।", f"The planet of your birth number and the ruler of your rising sign {rl[1]}.")}</p>')
    out.append(f'<h3>{T("आने वाले वर्षों के अंक", "Your personal years ahead")}</h3><table class="t"><tbody>'
               + ''.join(f'<tr><td>{y}</td><td><b>{py}</b></td><td>{P(*PYEAR[py])}</td></tr>' for y, py in n['years'][:6]) + '</tbody></table>')
    out.extend(numbers_extra(n, T, P))
    out.append(f'<p class="small">{P("अंक-ज्योतिष कुंडली से अलग एक परंपरा है; यहाँ यह केवल पूरक के रूप में है। जहाँ दोनों अलग बात कहें, वहाँ कुंडली को अधिक भार दें।", "Numerology is a separate tradition from the kundali; it is here only as a supplement. Where the two disagree, give the kundali more weight.")}</p>')
    return ''.join(out)



def numbers_extra(n, T, P):
    """Compound numbers, called name, Lo Shu grid, optional spellings, this month's number and the method note."""
    out, cp = [], []
    dc, nc = n.get('day_compound'), n.get('name_compound')
    if dc:
        cp.append('<li>' + P(f'जन्म-तिथि {dc}', f'Birth day {dc}') + ': ' + P(*n['day_compound_txt']) + '</li>')
    if nc and n.get('name_compound_txt'):
        cp.append('<li>' + P(f'नाम का कुल योग {nc}', f'Name total {nc}') + ': ' + P(*n['name_compound_txt']) + '</li>')
    if cp:
        out.append('<h3>' + T('दो अंकों वाले (संयुक्त) अंक', 'Compound numbers') + '</h3><p class="small">'
                   + P('परंपरा में इन्हें ऐसे पढ़ा जाता है:', 'Traditionally these are read as follows:') + '</p><ul>' + ''.join(cp) + '</ul>')
    c = n.get('called')
    if c:
        cn, cnum = c['name'], c['number']
        m = n['mulank']
        line = P(f'पुकार के नाम “{cn}” का अंक {cnum} है।', f'Your called name “{cn}” gives the number {cnum}.')
        if c.get('rel_m'):
            rc = rel_text(c['rel_m'])
            line += ' ' + P(f'यह अंक और आपका मूलांक {m} {rc[0]}।', f'This number and your birth number {m} {rc[1]}.')
        out.append('<p>' + line + '</p>')
    ls = n.get('loshu')
    if ls:
        def cell(k): return '<td>' + ((str(k) * ls['count'][k]) or '·') + '</td>'
        grid = '<table class="t loshu"><tbody>' + ''.join('<tr>' + ''.join(cell(k) for k in row) + '</tr>' for row in LOSHU_ROWS) + '</tbody></table>'
        notes = [P(*PLANE_TXT[k]) for k in ls['full']] + [P(*MISSING_TXT[k]) for k in ls['missing']]
        if ls['repeated']:
            rp = ', '.join(map(str, ls['repeated']))
            notes.append(P(f'जो अंक तीन या अधिक बार आए हैं ({rp}), उनका गुण बहुत तेज़ होता है; संतुलन रखें।',
                           f'Numbers that appear three or more times ({rp}) are very strong; keep them in balance.'))
        out.append('<h3>' + T('लो-शू ग्रिड', 'Lo Shu grid') + '</h3><p class="small">'
                   + P('जन्म-तारीख के अंक, मूलांक और भाग्यांक से बना 3x3 वर्ग।', 'A 3 by 3 square built from the digits of your birth date plus your birth and life-path numbers.')
                   + '</p>' + grid + '<ul>' + ''.join(f'<li>{x}</li>' for x in notes) + '</ul>')
    if n.get('spellings'):
        opts = ', '.join(f'{a} ({k})' for a, _t, k in n['spellings'])
        good = ', '.join(map(str, n.get('good_numbers') or []))
        out.append('<p class="small">' + P(f'यदि आप चाहें: आपके मूलांक के अनुकूल अंक {good} हैं। इन वर्तनियों से ऐसा अंक बनता है: {opts}। इसका कोई प्रमाण नहीं कि वर्तनी बदलने से कुछ बदलता है; यह केवल विकल्प है।',
                                            f'Only if you want it: numbers that suit your birth number are {good}. These spellings give such a number: {opts}. There is no proof that a spelling change alters anything; this is an option, not advice.') + '</p>')
    mn = n.get('month_now')
    if mn:
        out.append('<p>' + P(f'इस महीने का व्यक्तिगत अंक {mn} है।', f'Your personal month number now is {mn}.') + ' ' + P(*PMONTH[mn]) + '</p>')
    out.append('<p class="small">' + P('यहाँ नाम के अंक कैल्डियन पद्धति से निकाले गए हैं। व्यक्तिगत वर्ष = जन्म-दिन + जन्म-महीना + उस वर्ष के अंकों का योग, एक अंक तक घटाकर।',
                                        'Name numbers here use the Chaldean system. Personal year = birth day + birth month + the digits of that year, reduced to one digit.') + '</p>')
    return out


def _ticks(E, T, P):
    from ..v7.lifebook import KIND_EN, KIND_HI
    feedback = E.get('feedback') or []; events = E.get('events') or []; now = E['now']
    ticks, seen = [], set()
    def add(kd, year, month, checked=False):
        k = (kd, year, month or 0)
        if k in seen or not kd or not year: return
        seen.add(k)
        label = P(f'{year} के आसपास {KIND_HI.get(kd, kd)} — यह मेरे जीवन से मिला', f'Around {year}, {KIND_EN.get(kd, kd)} — this matched my life')
        ticks.append(f'<label><input type="checkbox" class="v7tick" data-kind="{kd}" data-year="{year}" data-month="{month or ""}"{" checked" if checked else ""}> {label}</label>')
    for m in feedback:
        if m.get('kind') and m.get('year'): add(m['kind'], int(m['year']), m.get('month'), True)
    for e in events:
        if e.get('kind') and e.get('year') and e['year'] < now.year:
            add(e['kind'], int(e['year']), e.get('month'), any(m.get('kind') == e['kind'] and int(m.get('year') or 0) == int(e['year']) for m in feedback))
    extra = list((E.get('allw') or {}).items()) + [(k, v) for k, v in (E.get('fam') or {}).items()] + [('income', E.get('inc') or []), ('lean', E.get('lean') or [])]
    for kd, ws in extra:
        for w in ws:
            if w.get('past'):
                add(kd, w['start'].year, w['start'].month, any(m.get('kind') == kd and int(m.get('year') or 0) == w['start'].year for m in feedback))
    if not ticks:
        ticks.append(f'<p>{P("जब पिछले समय आपके जीवन से मेल खाएँ, यहाँ चिह्न लगा सकेंगे।", "When a past period matches your life, you can tick it here.")}</p>')
    return (f'<div class="fb"><p>{P("नीचे बीते समय की खिड़कियाँ हैं। जो आपके जीवन से मिलें, उन्हें चुनें: पुस्तक जन्म-समय की जाँच दोबारा करेगी और तारीखें सुधरेंगी। चिह्नों के विषय (स्वास्थ्य सहित) और तारीखें कुंडली के साथ 90 दिन रखी जाती हैं। हटाने के लिए सभी चिह्न हटाकर सहेजें।", "Below are past windows. Tick the ones that matched your life: the book re-estimates the birth time using your feedback, not a verified birth record. Saving links event categories (including health) and dates to this chart for 90 days. Clear every tick and save to remove them.")}</p>'
            + ''.join(ticks[:20]) + f'<p><button type="button" class="icsbtn" data-kv3="feedback">{T("चिह्न सहेजें और पुस्तक फिर बनाएँ", "Save these ticks and rebuild the book")}</button></p></div>')
