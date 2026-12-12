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

Q = {
    'money': ('क्या मेरा धन बढ़ेगा और टिकेगा?', 'Will my money grow and stay steady?'),
    'career': ('मेरे काम और करियर का क्या होगा?', 'What will happen with my work and career?'),
    'marriage': ('विवाह और रिश्ते के बारे में कुंडली क्या कहती है?', 'What does my chart say about marriage and my relationship?'),
    'health': ('मेरी सेहत कैसी रहेगी?', 'How will my health be?'),
    'mind': ('मेरे मन को शांति कब मिलेगी?', 'When will my mind find peace?'),
    'conflict': ('विरोधी, केस और कर्ज़ से कब छुटकारा मिलेगा?', 'When will I be free of opponents, cases and debt?'),
    'children': ('संतान के बारे में क्या लिखा है?', 'What is written about children?'),
    'family': ('परिवार: माता, पिता, भाई-बहन', 'Family: mother, father, brothers and sisters'),
    'property': ('क्या मेरा अपना घर या ज़मीन होगी?', 'Will I have my own home or land?'),
    'foreign': ('क्या विदेश जाने या बसने का योग है?', 'Is there a chance to go or settle abroad?'),
    'education': ('पढ़ाई और कौशल में आगे क्या?', 'What next in education and skills?'),
}
ORDER = ['money', 'career', 'marriage', 'health', 'mind', 'conflict', 'children', 'family', 'property', 'foreign', 'education']
CONF = {'high': ('स्पष्ट', 'clear'), 'medium': ('संभावित', 'likely'), 'low': ('संभव', 'possible')}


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
    rank = sorted((a for a in areas.values() if a['key'] in ('money', 'career', 'marriage', 'health', 'mind', 'children', 'property', 'conflict', 'education', 'foreign')),
                  key=lambda a: a['score'])
    worst = [a for a in rank if a['level'] in ('hard', 'weak')][:3]
    best = [a for a in rank[::-1] if a['level'] in ('very strong', 'strong')][:3]

    # ---------------------------------------------------------------- cover (free)
    place = inp.get('place_short_en') or inp.get('place_en', '')
    place_hi = inp.get('place_short_hi') or place
    cover = (f'<div class="v7cover"><div class="cover"><div class="brand">kundali.lifebook</div>'
             f'<h1>{T("जीवन-पुस्तक", "Life Book")}</h1><div class="who">{name}</div>'
             f'<div class="meta">{lg.d(birth)} · {birth.hour:02d}:{birth.minute:02d} · {_x(T(place_hi, place))}</div>'
             f'<p class="line">{P("यह पुस्तक आपकी कुंडली को सीधी भाषा में पढ़ती है: अभी क्या चल रहा है, क्यों, कब तक, और आप क्या कर सकते हैं। अच्छी बातें भी, कठिन बातें भी।", "This book reads your chart in plain words: what is happening now, why, for how long, and what you can do. The good parts and the hard parts.")}</p>'
             f'</div></div>')

    # ---------------------------------------------------------------- one page: your life right now (free)
    lvl = hard['level']
    until = hard.get('until')
    hc = (f'<div class="hardcard l{lvl}"><div class="small">{T("अभी का समय", "Right now")}</div>'
          f'<div class="big">{T(*X.HARD_LEVEL[lvl])} {T("दबाव", "pressure")}</div><p>{P(*X.HARD_TEXT[lvl])}</p>'
          + (f'<p class="until">{T("कब हल्का होगा: ", "Eases from: ")}{ym(until)}</p>' if until else '') + '</div>')
    tops = (f'<div class="grid2"><div class="card"><h3>{T("आपकी कुंडली के मज़बूत पक्ष", "Strongest parts of your chart")}</h3><ul>'
            + (''.join(f'<li>{T(*a["title"])} {pill(a["level"])}</li>' for a in best) or f'<li>{T("कोई पक्ष बहुत मज़बूत नहीं; कई पक्ष मिले-जुले हैं।", "No area stands out as strong; many are mixed.")}</li>') + '</ul></div>'
            f'<div class="card"><h3>{T("जहाँ सबसे अधिक संघर्ष है", "Where the chart shows most struggle")}</h3><ul>'
            + (''.join(f'<li>{T(*a["title"])} {pill(a["level"])}</li>' for a in worst) or f'<li>{T("दूसरों की तुलना में कोई पक्ष कमज़ोर या कठिन नहीं।", "Compared with most people, no area is weak or hard.")}</li>') + '</ul></div></div>')
    nxt = next((p for p in R.periods_ahead(10) if p[1] > E['now'] and p[3] == 'good'), None)
    nxt_line = (P(f'अगला अच्छा दौर: {X_PL(nxt[0])[0]} की उप-दशा, {rng(nxt[1], nxt[2])}।', f'Next favourable stretch: the {nxt[0]} sub-period, {rng(nxt[1], nxt[2])}.')
                if nxt else P('अगले दस वर्ष में कोई बहुत अनुकूल उप-दशा नहीं दिखती; प्रगति धीमी पर लगातार मेहनत से होगी।', 'No strongly favourable sub-period shows in the next ten years; progress will come slowly, through steady effort.'))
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
        bt = P('जन्म-समय पक्का नहीं है: समय से जुड़ी तारीखें कुछ सप्ताह आगे-पीछे हो सकती हैं। कुछ पुरानी घटनाएँ डालकर समय जाँच सकते हैं।', 'The birth time is not confirmed: dates that depend on it can shift by a few weeks. You can check the time by adding a few past events.')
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

    # ---------------------------------------------------------------- 1. now and why
    now_b = []
    if md:
        now_b.append(f'<p>{P(f"आपके जीवन का यह बड़ा अध्याय {X_PL(md[0])[0]} की मुख्य दशा है ({rng(md[1], md[2])})। इस दौर में {X.PERIOD_THEME[md[0]][0]}", f"The big chapter of your life now is the main period of {md[0]} ({rng(md[1], md[2])}). What this phase brings: {X.PERIOD_THEME[md[0]][1]}")} {tpill(md[3])}</p>')
        ar = R.areas_of(md[0])
        if ar: now_b.append(f'<p>{P("यह दशा जीवन के इन हिस्सों को सक्रिय करती है: " + ", ".join(a[0] for a in ar) + "।", "This period switches on these parts of life: " + ", ".join(a[1] for a in ar) + ".")}</p>')
    if ad:
        now_b.append(f'<p>{P(f"उसके भीतर अभी {X_PL(ad[0])[0]} की उप-दशा चल रही है ({rng(ad[1], ad[2])}): {X.PERIOD_THEME[ad[0]][0]}", f"Inside it, the sub-period of {ad[0]} is running ({rng(ad[1], ad[2])}): {X.PERIOD_THEME[ad[0]][1]}")} {tpill(ad[3])}</p>')
        if md: now_b.append(f'<p>{P(*_pair_line(R, md[0], ad[0]))}</p>')
    if hard['reasons']:
        now_b.append(f'<h3>{T("दबाव क्यों है", "Why the pressure")}</h3>' + ul(hard['reasons']))
    else:
        now_b.append(f'<p>{P("इस समय कोई बड़ा कठिन कारक सक्रिय नहीं है।", "No major hard factor is active right now.")}</p>')
    sat = R.saturn()
    if sat and not sat.get('on') and sat.get('next'):
        a, b = sat['next']
        now_b.append(f'<p class="small">{P(f"शनि की अगली साढ़ेसाती: {rng(a, b)}।", f"Saturn’s next seven-and-a-half-year phase (sade sati): {rng(a, b)}.")}</p>')
    s1 = S('now', 'अभी क्या चल रहा है, और क्यों', 'What is happening now, and why', ''.join(now_b))

    # ---------------------------------------------------------------- 2. when it gets better
    rows = []
    for p, a, b, tone, sc, m in R.periods_ahead(10, with_main=True):
        isnow = a <= E['now'] < b
        who = T(f'{X_PL(m)[0]} – {X_PL(p)[0]}', f'{m} – {p}') if m != p else T(*X_PL(p))
        rows.append(f'<tr class="{"now" if isnow else ""}"><td>{rng(a, b)}</td><td>{who}</td><td>{tpill(tone)}</td><td>{P(*X.PERIOD_THEME[p])}</td></tr>')
    tl = (f'<table class="t"><thead><tr><th>{T("कब", "When")}</th><th>{T("ग्रह", "Planet")}</th><th>{T("कैसा", "How it feels")}</th><th>{T("क्या आगे आता है", "What comes forward")}</th></tr></thead>'
          f'<tbody>{"".join(rows)}</tbody></table>')
    yrs = [y for y in (E.get('years') or []) if y['end'] > E['now']][:6]
    yg = {'strong': ('अच्छा', 'Good'), 'average': ('सामान्य', 'Average'), 'weak': ('कठिन', 'Hard')}
    ytab = ''
    if yrs:
        ytab = (f'<h3>{T("जन्मदिन से जन्मदिन: अगले वर्ष", "Birthday to birthday: the next years")}</h3><table class="t"><tbody>'
                + ''.join(f'<tr class="{"now" if y.get("now") else ""}"><td>{lg.d(y["start"])} – {lg.d(y["end"])}</td><td><span class="pill m-{(y.get("g") or {}).get("grade", "average")}">{T(*yg.get((y.get("g") or {}).get("grade", "average"), yg["average"]))}</span></td></tr>' for y in yrs)
                + '</tbody></table>')
    ics = f'<p><a class="icsbtn" href="#" data-kv3="ics">{T("मुख्य तिथियाँ कैलेंडर में डाउनलोड करें", "Download a calendar of the key dates")}</a></p>'
    s2 = S('ahead', 'कब बेहतर होगा: अगले दस वर्ष', 'When it gets better: the next ten years',
           f'<p>{P("नीचे हर उप-दशा है: मुख्य दशा और उप-दशा के ग्रह, आपकी कुंडली के लिए वह कैसी है, और उसमें क्या आगे आता है। कैसी है, यह दोनों ग्रहों को साथ पढ़कर तय होता है: उप-दशा का ग्रह मुख्य दशा के ग्रह से किस स्थान पर है, और दोनों मित्र हैं या नहीं। हरा = अनुकूल, पीला = मिला-जुला, लाल = कठिन।", "Below is every sub-period: the main-period and sub-period planets, how it tends to feel for your chart, and what it brings forward. How it feels comes from reading the two planets together: where the sub-period planet sits counted from the main-period planet, and whether the two are friends. Green = favourable, yellow = mixed, red = difficult.")}</p>'
           + tl + ytab + ics)

    # ---------------------------------------------------------------- 3. your questions answered
    qa = [f'<p>{P("हर प्रश्न का उत्तर एक ही क्रम में: सीधा उत्तर, कुंडली में कारण, कब, क्या करें और किससे बचें।", "Each question is answered in the same order: the straight answer, the reasons in your chart, when, and what to do and avoid.")}</p>']
    for key in ORDER:
        if key == 'family':
            blocks = []
            for fk in ('mother', 'father', 'siblings'):
                a = areas[fk]
                nx = a['next'][:2]
                blocks.append(f'<h3>{T(*a["title"])} {pill(a["level"])}</h3><p>{P(*a["verdict"])}</p>' + ul(a['lines'][:3], 'why')
                              + (f'<p class="small">{T("ध्यान देने योग्य समय: ", "Times to note: ")}{", ".join(rng(w["start"], w["end"]) for w in nx)}</p>' if nx else ''))
            qa.append(f'<div class="card" id="q-family"><h3>{T(*Q["family"])}</h3>{"".join(blocks)}</div>')
            continue
        a = areas[key]
        nx = a['next'][:3]
        when = ''
        if nx:
            lab = (T('आपके विवाह के लिए अच्छे समय', 'Good times for your marriage') if key == 'marriage' and married else T('सबसे स्पष्ट खिड़कियाँ', 'Clearest windows'))
            if key in ('health',): lab = T('सावधानी के समय (जाँच कराएँ)', 'Times to be careful (get checked)')
            if key in ('conflict',): lab = T('तंगी और दबाव के समय', 'Lean, high-pressure times')
            when += f'<p><b>{lab}:</b> ' + '; '.join(f'{rng(w["start"], w["end"])} ({T(*CONF.get(w.get("conf"), CONF["low"]))})' for w in nx) + '</p>'
        per = [x for x in a.get('periods') or [] if x[2] > E['now']][:4]
        if per:
            when += (f'<p><b>{T("जो दशाएँ इस पक्ष को सक्रिय करती हैं", "Periods that switch this area on")}:</b> '
                     + '; '.join(f'{T(*X_PL(p))} {rng(a_, b_)} {tpill(t)}' for p, a_, b_, t in per) + '</p>')
        if not when and X.AREA[key]['win']:
            when = f'<p>{P("अगले दस वर्ष में इसके लिए कोई स्पष्ट खिड़की नहीं दिखती। इसका अर्थ यह नहीं कि कुछ नहीं होगा; अर्थ यह है कि परिणाम आपके प्रयास पर अधिक टिका है।", "No clear window for this shows in the next ten years. That does not mean nothing will happen; it means the result rests more on your own effort.")}</p>'
        if when: when = f'<h3>{T("कब", "When")}</h3>' + when
        grp = 0 if a['level'] in ('very strong', 'strong') else 1 if a['level'] == 'mixed' else 2
        ans = X.ANSWER.get(key)
        body = ((f'<p class="answer"><b>{T("सीधा उत्तर", "Straight answer")}:</b> {P(*ans[grp])}</p>' if ans else '')
                + f'<p class="verdict">{pill(a["level"])} {P(*a["verdict"])}</p>'
                f'<h3>{T("कुंडली में कारण", "Why, in your chart")}</h3>' + ul(a['lines'], 'why') + when)
        if key == 'health' and a.get('body'):
            body += f'<p><b>{T("शरीर के हिस्से जिन पर ध्यान दें", "Parts of the body to look after")}:</b> {", ".join(T(*b) for b in a["body"])}</p>'
        if a.get('advice'):
            do, avoid = a['advice']
            body += f'<div class="do"><b>{T("क्या करें", "Do")}</b>{P(*do)}</div><div class="avoid"><b>{T("किससे बचें", "Avoid")}</b>{P(*avoid)}</div>'
        qa.append(f'<div class="card" id="q-{key}"><h3>{T(*Q[key])}</h3>{body}</div>')
    try:
        from ..v7.authentic import partner_match_block
        if (E.get('tech') or {}).get('match'): qa.append(partner_match_block(E['tech']['match'], P, T))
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
        cells.append(f'<div class="m"><b>{ym(m["start"])}</b><span class="pill m-{g}">{T(*X.MONTH_GRADE.get(g, X.MONTH_GRADE["average"]))}</span>'
                     + (f'<p class="small"><b>{T(*X_PL(lord))}:</b> {P(*th)}</p>' if th else '')
                     + f'<p class="small">{P(*X.pick(X.MONTH_TIP.get(g, X.MONTH_TIP["average"]), tip_n[g]))}</p></div>')
    muh = E.get('muh') or {}
    s4 = S('months', 'अगले 12 महीने', 'The next 12 months',
           f'<p>{P("हर महीना आपके जन्मदिन-वर्ष के हिसाब से है (महीना जन्म-तिथि से शुरू होता है)।", "Each month is counted from your birthday-year (a month starts on your birth date).")}</p>'
           f'<div class="months">{"".join(cells)}</div>')

    # ---------------------------------------------------------------- 5. who you are
    self_a = areas['self']
    you = [f'<p>{P(LAGNA_HI.get(lag, ""), LAGNA_EN.get(lag, ""))}</p>', f'<p class="verdict">{pill(self_a["level"])} {P(*self_a["verdict"])}</p>', ul(self_a['lines'], 'why')]
    you.append(f'<p>{P("याद रखें: कुंडली प्रवृत्ति बताती है। आपके फैसले, मेहनत और आदतें उसी प्रवृत्ति को आकार देते हैं।", "Remember: the chart shows tendencies. Your decisions, effort and habits shape them.")}</p>')
    from ..career import find as _career, render as _career_html
    from .numerology import mulank as _mul
    you.append(f'<h3>{T("आपके लिए उपयुक्त काम", "Work that suits you")}</h3>' + _career_html(_career(F.c, _mul(birth.date() if hasattr(birth, "date") else birth)), T, P))
    s5 = S('you', 'आप कौन हैं', 'Who you are', ''.join(you))

    # ---------------------------------------------------------------- 6. numbers
    nmr = numerology(birth, nm_en, F.LL, F, E['now'])
    nmr.update(numerology_plus(birth, nm_en, inp.get('called_name')))
    nmr['month_now'] = personal_month(birth.date() if hasattr(birth, 'date') else birth, E['now'].year, E['now'].month)
    s6 = S('numbers', 'आपके अंक (अंक-ज्योतिष)', 'Your numbers (numerology)', numbers_block(nmr, T, P, lg))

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
    pr.append(f'<p class="note">{P("रत्न: यह पुस्तक कोई रत्न नहीं सुझाती। रत्न ग्रह के पूरे प्रभाव को बढ़ाता है, अच्छे और बुरे दोनों को। किसी भरोसेमंद जानकार की पूरी जाँच के बिना, और उस ग्रह की कठिन दशा में, रत्न न पहनें।", "Gemstones: this book does not recommend one. A stone strengthens a planet’s whole effect, good and bad. Do not wear one without a full check by someone you trust, and never during a hard period of that planet.")}</p>')
    s7 = S('practices', 'सादे अभ्यास', 'Simple practices', ''.join(pr))

    # ---------------------------------------------------------------- 8. what felt true + past check (kept from the earlier Life Book)
    s8 = S('feedback', 'क्या सच लगा', 'What felt true', _ticks(E, T, P))
    try:
        from ..v7.appendix import render_verify
        s9 = S('verify', 'बीते वर्षों की जाँच', 'A check of past years', render_verify(lg, E['allw'], (E.get('tech') or {}).get('failed') or [], E['now']))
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

    toc_items = [('now', ('अभी क्या चल रहा है', 'What is happening now')), ('ahead', ('कब बेहतर होगा', 'When it gets better')),
                 ('answers', ('आपके प्रश्न', 'Your questions')), ('months', ('अगले 12 महीने', 'The next 12 months')), ('you', ('आप कौन हैं', 'Who you are')),
                 ('numbers', ('आपके अंक', 'Your numbers')), ('practices', ('सादे अभ्यास', 'Simple practices')), ('feedback', ('क्या सच लगा', 'What felt true')),
                 ('verify', ('बीते वर्षों की जाँच', 'A check of past years')), ('method', ('यह पुस्तक कैसे बनी', 'How this book was made'))]
    toc = f'<div class="sec toc"><h3>{T("इस पुस्तक में", "In this book")}</h3><ol>' + ''.join(f'<li><a href="#{k}">{T(*t)}</a></li>' for k, t in toc_items) + '</ol></div>'

    body = cover + glance + janma + toc + s1 + s2 + s3 + s4 + s5 + s6 + s7 + s8 + s9 + s10
    data = {"name": nm_en, "years": [int(y["start"].year) for y in yrs]}
    body += f'<div id="v7data" hidden>{_x(json.dumps(data, ensure_ascii=False))}</div>'
    title = T(f'{nm_hi} · जीवन-पुस्तक', f'{nm_en} · Life Book')
    html = page(_x(title), body, 'en' if (L == 'en' or is_hl) else 'hi')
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
               f'<p><b>{T("स्वास्थ्य", "Health")}:</b> {P(*d["health"])}</p>')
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
    return (f'<div class="fb"><p>{P("नीचे बीते समय की खिड़कियाँ हैं। जो आपके जीवन से मिलें, उन्हें चुनें: पुस्तक जन्म-समय की जाँच दोबारा करेगी और तारीखें सुधरेंगी। चिह्नों के विषय (स्वास्थ्य सहित) और तारीखें कुंडली के साथ 90 दिन रखी जाती हैं। हटाने के लिए सभी चिह्न हटाकर सहेजें।", "Below are past windows. Tick the ones that matched your life: the book re-checks the birth time and recalculates the dates using your feedback. Saving links event categories (including health) and dates to this chart for 90 days. Clear every tick and save to remove them.")}</p>'
            + ''.join(ticks[:20]) + f'<p><button type="button" class="icsbtn" data-kv3="feedback">{T("चिह्न सहेजें और पुस्तक फिर बनाएँ", "Save these ticks and rebuild the book")}</button></p></div>')
