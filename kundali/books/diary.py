"""The Life Diary: everything the kundali says, in plain words, told as the story of a life.

No charts and no tables of degrees. Order: your life on one page → who you are → the chapters of your life from
birth to old age → every part of life in detail → the next ten years, year by year → your numbers → closing notes.
It shares the one Reading with the Life Book and the Complete Kundali, so the three never disagree."""
import html as _h
import datetime as dt
from . import texts as X
from .numerology import numerology, personal_year, PYEAR
from .style import page
from .reading import X_PL
from .lifebook import numbers_block, CONF, Q

DIARY_ORDER = ['self', 'mind', 'career', 'money', 'marriage', 'children', 'health', 'education', 'mother', 'father', 'siblings',
               'property', 'foreign', 'conflict', 'friends', 'spirit']


def _x(s): return _h.escape(str(s), quote=False)


def render(inp, L, now, E, F, R):
    from ..v7.report_v7 import Lang
    from ..v7.lifebook import LAGNA_EN, LAGNA_HI, KIND_EN, KIND_HI
    from ..v7.authentic import NAK_EN, NAK_HI, EVOLVE_EN, EVOLVE_HI
    from ..disclaimer import DISC_EN, DISC_HI, CONSULT
    is_hl = L == 'hl'
    lg = Lang('hi' if is_hl else L); T, P = lg.t, lg.p
    nm_en = inp['name_en']; nm_hi = inp.get('name_hi') or nm_en
    name = _x(nm_en if L == 'en' else T(nm_hi, nm_en))
    birth = E['birth']; NOW = E['now']

    def ym(d): return lg.ym(d) if d else ''
    def rng(a, b): return f'{ym(a)} – {ym(b)}' if (a.year, a.month) != (b.year, b.month) else ym(a)
    def age(d): return max(0, int((d - birth).days / 365.25))
    def pill(level): return f'<span class="pill lv-{level.replace(" ", "-")}">{T(*X.LEVEL[level])}</span>'
    def tpill(t): return f'<span class="pill t-{t}">{T(*X.TONE[t])}</span>'
    def S(key, th, te, body): return f'<div class="sec" id="{key}"><h2 class="h">{T(th, te)}</h2>{body}</div>'
    def ul(items, cls=''): return f'<ul class="{cls}">' + ''.join(f'<li>{P(*i)}</li>' for i in items) + '</ul>' if items else ''
    def kind(kd): return (KIND_HI.get(kd, kd), KIND_EN.get(kd, kd))

    areas = {a['key']: a for a in R.all_areas()}
    phases = [(p, max(a, birth), b, t, sc) for p, a, b, t, sc in R.life_phases() if age(a) < 95 and b > birth]
    cur = R.current(); hard = R.hard()

    # ---------------------------------------------------------------- cover + one page (free)
    place = inp.get('place_short_en') or inp.get('place_en', ''); place_hi = inp.get('place_short_hi') or place
    cover = (f'<div class="cover"><div class="brand">kundali.lifebook</div><h1>{T("जीवन-डायरी", "The Life Diary")}</h1><div class="who">{name}</div>'
             f'<div class="meta">{lg.d(birth)} · {birth.hour:02d}:{birth.minute:02d} · {_x(T(place_hi, place))}</div>'
             f'<p class="line">{P("आपकी कुंडली जो कुछ कहती है, सब कुछ सीधी भाषा में: आप कौन हैं, जीवन के अध्याय, हर पक्ष, और आने वाले दस वर्ष। बिना कुंडली-चित्र, बिना कठिन शब्द, और बिना मीठा किए।", "Everything your kundali says, in plain words: who you are, the chapters of your life, every part of life, and the next ten years. No charts, no hard words, and nothing sugar-coated.")}</p></div>')
    ranked = sorted(areas.values(), key=lambda a: a['score'])
    best = [a for a in ranked[::-1] if a['level'] in ('very strong', 'strong')][:4]
    worst = [a for a in ranked if a['level'] in ('hard', 'weak')][:4]
    goodp = max(phases, key=lambda p: p[4]) if phases else None
    hardp = min(phases, key=lambda p: p[4]) if phases else None
    g = [f'<p class="answer">{P(X.MOON_SIGN[F.ms][0], X.MOON_SIGN[F.ms][1])}</p>',
         f'<div class="grid2"><div class="card"><h3>{T("जीवन के मज़बूत पक्ष", "The strong parts of your life")}</h3><ul>'
         + (''.join(f'<li>{T(*a["title"])} {pill(a["level"])}</li>' for a in best) or f'<li>{T("कोई पक्ष बहुत आगे नहीं; अधिकतर मिले-जुले।", "None stands far ahead; most are mixed.")}</li>') + '</ul></div>'
         f'<div class="card"><h3>{T("जीवन के कठिन पक्ष", "The hard parts of your life")}</h3><ul>'
         + (''.join(f'<li>{T(*a["title"])} {pill(a["level"])}</li>' for a in worst) or f'<li>{T("दूसरों की तुलना में कोई पक्ष कमज़ोर नहीं।", "Compared with most people, no area is weak.")}</li>') + '</ul></div></div>']
    if goodp and hardp:
        g.append(f'<p>{P(f"जीवन का सबसे सहायक अध्याय: {X_PL(goodp[0])[0]} की दशा, {goodp[1].year}–{goodp[2].year} (उम्र {age(goodp[1])}–{age(goodp[2])})। सबसे कठिन अध्याय: {X_PL(hardp[0])[0]} की दशा, {hardp[1].year}–{hardp[2].year} (उम्र {age(hardp[1])}–{age(hardp[2])})।", f"The most supportive chapter of your life: the {goodp[0]} period, {goodp[1].year}–{goodp[2].year} (age {age(goodp[1])}–{age(goodp[2])}). The hardest chapter: the {hardp[0]} period, {hardp[1].year}–{hardp[2].year} (age {age(hardp[1])}–{age(hardp[2])}).")}</p>')
    glance = S('glance', 'एक पृष्ठ में आपका जीवन', 'Your life on one page', ''.join(g))
    rect = E.get('rect') or {}
    bt = (P(f'आपकी बताई घटनाओं से जन्म-समय जाँचा गया: {E["used"]:%H:%M} प्रयोग हुआ।', f'Birth time checked against your life events: {E["used"]:%H:%M} is used.') if rect.get('done') and rect.get('offset')
          else P('जन्म-समय रिकॉर्ड से है।', 'The birth time is from a record.') if inp.get('time_sure')
          else P('जन्म-समय पक्का नहीं है; समय पर टिकी तारीखें कुछ सप्ताह आगे-पीछे हो सकती हैं।', 'The birth time is not confirmed; dates that depend on it can shift by a few weeks.'))
    janma = S('janma', 'जन्म विवरण', 'Birth details',
              f'<p>{T("नाम", "Name")}: <b>{name}</b> · {T("जन्म", "Born")}: {lg.d(birth)}, {birth.hour:02d}:{birth.minute:02d}, {_x(T(place_hi, place))}</p>'
              f'<p>{T("लग्न (जन्म के समय उदय राशि)", "Rising sign")}: <b>{lg.sg(F.lag)}</b> · {T("चंद्र राशि", "Moon sign")}: <b>{lg.sg(F.ms)}</b></p><p class="small">{bt}</p>')

    # ---------------------------------------------------------------- 1. who you are
    nak = int((F.c.pos['Moon'] % 360) // (360 / 27)) % 27
    d9 = F.c.varga('Asc', 9) % 12
    you = [f'<h3>{T("बाहर से आप कैसे दिखते हैं", "How you come across")}</h3><p>{P(LAGNA_HI.get(F.lag, ""), LAGNA_EN.get(F.lag, ""))}</p>',
           f'<h3>{T("भीतर से आप कैसे हैं", "What you are like inside")}</h3><p>{P(*X.MOON_SIGN[F.ms])}</p>'
           f'<p>{P(f"गहरे स्तर पर आपका स्वभाव {NAK_HI[nak]} है।", f"At a deeper level you are {NAK_EN[nak]}.")}</p>',
           f'<h3>{T("उम्र के साथ आप कैसे बदलते हैं", "How you change with age")}</h3><p>{P(f"जीवन के दूसरे भाग में आप {EVOLVE_HI[d9]} होते जाते हैं।", f"In the second half of life you become {EVOLVE_EN[d9]}.")}</p>']
    for k in ('self', 'mind'):
        a = areas[k]
        you.append(f'<h3>{T(*a["title"])} {pill(a["level"])}</h3><p>{P(*a["verdict"])}</p>' + ul(a['lines'], 'why'))
    s1 = S('you', 'आप कौन हैं', 'Who you are', ''.join(you))

    # ---------------------------------------------------------------- 2. the chapters of your life
    past_w = []
    for kd, ws in list((E.get('allw') or {}).items()) + list((E.get('fam') or {}).items()):
        for w in ws: past_w.append((kd, w))
    ch = [f'<p>{P("आपका जीवन बड़े अध्यायों में चलता है; हर अध्याय एक ग्रह की मुख्य दशा है। हर अध्याय में लिखा है: वह कब है, आपकी उम्र, कैसा है, क्या आगे आता है, और कुंडली उसमें कौन-सी घटनाएँ चिह्नित करती है।", "Your life runs in big chapters; each chapter is the main period of one planet. For each: when it is, your age, how it feels, what comes forward, and which events the chart marks in it.")}</p>']
    for p, a, b, tone, sc in phases:
        state = 'now' if a <= NOW < b else 'past' if b <= NOW else 'ahead'
        lab = {'now': ('अभी', 'Now'), 'past': ('बीता', 'Looking back'), 'ahead': ('आगे', 'Ahead')}[state]
        am = (age(a) + age(b)) / 2
        stage = next((st for lo, hi, st in X.AGE_STAGE if lo <= am < hi), X.AGE_STAGE[-1][2])
        ar = R.areas_of(p)
        evs = sorted([(kd, w) for kd, w in past_w if a <= w['start'] < b and w.get('conf') in ('high', 'medium')], key=lambda x: x[1]['start'])[:6]
        body = (f'<p class="small">{T(*lab)} · {T("उम्र", "age")} {age(a)}–{age(b)} · {T(*stage)}</p>'
                f'<p>{P(*X.PHASE_TONE[tone])} {P(X.PERIOD_THEME[p][0], X.PERIOD_THEME[p][1][:1].upper() + X.PERIOD_THEME[p][1][1:])}</p>'
                + (f'<p>{P("इस अध्याय में जीवन के ये हिस्से सक्रिय रहते हैं: " + ", ".join(x[0] for x in ar) + "।", "Parts of life switched on in this chapter: " + ", ".join(x[1] for x in ar) + ".")}</p>' if ar else '')
                + (f'<p><b>{T("कुंडली इस अध्याय में चिह्नित करती है", "The chart marks in this chapter")}:</b> '
                   + '; '.join(f'{T(*kind(kd))} {ym(w["start"])}' for kd, w in evs) + '</p>' if evs else ''))
        if state == 'now':
            subs = [(k[-1], s_, e_) + R.ptone(k[-1]) for k, s_, e_ in R.spans(2, a, b)]
            body += (f'<p><b>{T("इस अध्याय के भीतर के दौर", "The phases inside this chapter")}:</b></p><ul>'
                     + ''.join(f'<li>{rng(s_, e_)}: {T(*X_PL(q))} {tpill(t)}</li>' for q, s_, e_, t, _ in subs) + '</ul>')
        ch.append(f'<div class="card"><h3>{T(*X_PL(p))} · {a.year}–{b.year} {tpill(tone)}</h3>{body}</div>')
    s2 = S('chapters', 'आपके जीवन के अध्याय', 'The chapters of your life', ''.join(ch))

    # ---------------------------------------------------------------- 3. every part of life
    ap = []
    for key in DIARY_ORDER:
        if key in ('self', 'mind'): continue
        a = areas[key]
        grp = 0 if a['level'] in ('very strong', 'strong') else 1 if a['level'] == 'mixed' else 2
        ans = X.ANSWER.get(key)
        b = [f'<p class="answer">{P(*ans[grp])}</p>' if ans else '', f'<p class="verdict">{pill(a["level"])} {P(*a["verdict"])}</p>',
             f'<h3>{T("कुंडली क्या कहती है", "What the chart says")}</h3>' + ul(a['lines'], 'why')]
        if key == 'health' and a.get('body'):
            b.append(f'<p><b>{T("शरीर के हिस्से जिन पर ध्यान दें", "Parts of the body to look after")}:</b> {", ".join(T(*x) for x in a["body"])}</p>')
        pw = [w for w in a['past'] if w.get('conf') in ('high', 'medium')][-3:]
        if pw: b.append(f'<p><b>{T("बीते समय में कुंडली ने चिह्नित किया", "Marked in the past")}:</b> ' + '; '.join(rng(w['start'], w['end']) for w in pw) + '</p>')
        nx = a['next'][:3]
        if nx: b.append(f'<p><b>{T("आगे की सबसे स्पष्ट खिड़कियाँ", "Clearest windows ahead")}:</b> ' + '; '.join(f'{rng(w["start"], w["end"])} ({T(*CONF.get(w.get("conf"), CONF["low"]))})' for w in nx) + '</p>')
        per = [x for x in a.get('periods') or [] if x[2] > NOW][:4]
        if per: b.append(f'<p><b>{T("जो दशाएँ इसे सक्रिय करती हैं", "Periods that switch it on")}:</b> ' + '; '.join(f'{T(*X_PL(q))} {rng(s_, e_)} {tpill(t)}' for q, s_, e_, t in per) + '</p>')
        if a.get('advice'):
            do, avoid = a['advice']
            b.append(f'<div class="do"><b>{T("क्या करें", "Do")}</b>{P(*do)}</div><div class="avoid"><b>{T("किससे बचें", "Avoid")}</b>{P(*avoid)}</div>')
        ap.append(f'<div class="card" id="a-{key}"><h3>{T(*a["title"])}</h3>{"".join(b)}</div>')
    try:
        from ..v7.authentic import partner_match_block
        if (E.get('tech') or {}).get('match'): ap.append(partner_match_block(E['tech']['match'], P, T))
    except Exception:
        pass
    s3 = S('areas', 'जीवन का हर पक्ष', 'Every part of your life', ''.join(ap))

    # ---------------------------------------------------------------- 4. the next ten years, year by year
    yrs = [y for y in (E.get('years') or []) if y['end'] > NOW][:10]
    yg = {'strong': ('अच्छा वर्ष', 'A good year'), 'average': ('सामान्य वर्ष', 'An average year'), 'weak': ('कठिन वर्ष', 'A hard year')}
    yb = []
    all_w = [(kd, w) for kd, ws in list((E.get('allw') or {}).items()) + list((E.get('fam') or {}).items()) + [('income', E.get('inc') or []), ('lean', E.get('lean') or [])] for w in ws]
    for y in yrs:
        grade = (y.get('g') or {}).get('grade', 'average')
        mid = y['mid']
        subs = [(k[-1], s_, e_) + R.ptone(k[-1]) for k, s_, e_ in R.spans(2, y['start'], y['end'])]
        sat = None
        try:
            d = (F.sign_at('Saturn', mid) - F.ms) % 12
            sat = {11: ('साढ़ेसाती शुरू (पहला चरण): ख़र्च, नींद और मन पर बोझ बढ़ता है; बड़े जोखिम टालें।', 'Sade sati begins (first phase): spending, sleep and the mind come under strain; avoid big risks.'),
                   0: ('साढ़ेसाती का सबसे भारी, बीच का चरण: शरीर, मन और प्रतिष्ठा पर दबाव; धीरे और सावधानी से चलें।', 'Sade sati, the heaviest middle phase: pressure on body, mind and standing; move slowly and carefully.'),
                   1: ('साढ़ेसाती का अंतिम चरण: पैसे और परिवार पर बोझ, पर दबाव अब घटने लगता है।', 'Sade sati, last phase: strain on money and family, but the pressure is now easing.'),
                   7: ('शनि आपकी चंद्र राशि से आठवें (अष्टम शनि): अचानक रुकावटें, स्वास्थ्य और छिपी परेशानियाँ; जोखिम और कर्ज़ से बचें।', 'Saturn is 8th from your Moon sign: sudden blocks, health and hidden troubles; avoid risks and debt.'),
                   3: ('शनि आपकी चंद्र राशि से चौथे: घर, माँ और मन की शांति पर दबाव; घर या वाहन के बड़े फ़ैसले सोच-समझकर लें।', 'Saturn is 4th from your Moon sign: pressure on home, mother and peace of mind; think hard before big home or vehicle decisions.')}.get(d)
        except Exception:
            pass
        ev = sorted([(kd, w) for kd, w in all_w if y['start'] <= w['mid'] < y['end']], key=lambda x: x[1]['start'])
        py = personal_year(birth.date(), y['start'].year)
        gg = y.get('g') or {}
        why = []
        for v, hi_p, en_p, hi_n, en_n in ((gg.get('ss', 0), 'गुरु और शनि का गोचर सहारा देता है', 'Jupiter and Saturn transits give support', 'गुरु और शनि का गोचर कमज़ोर है', 'Jupiter and Saturn transits are weak for you'),
                                         (gg.get('vs', 0), 'वर्ष-कुंडली (जन्मदिन की कुंडली) अच्छी है', 'the birthday chart for the year is good', 'वर्ष-कुंडली (जन्मदिन की कुंडली) कमज़ोर है', 'the birthday chart for the year is weak')):
            if v > 0.15: why.append((v, hi_p, en_p))
            elif v < -0.15: why.append((v, hi_n, en_n))
        why = [(h_, e_) for _, h_, e_ in sorted(why, key=lambda x: -x[0] if grade != 'weak' else x[0])]
        lines = [f'<p><span class="pill m-{grade}">{T(*yg.get(grade, yg["average"]))}</span>'
                 + (f' {P("कारण: " + "; ".join(w[0] for w in why) + "। चल रही दशाएँ नीचे हैं।", "Why: " + "; ".join(w[1] for w in why) + ". The running periods are listed below.")}' if why else '') + '</p>',
                 f'<p><b>{T("चल रही दशाएँ", "Running periods")}:</b> ' + '; '.join(f'{T(*X_PL(q))} ({rng(max(s_, y["start"]), min(e_, y["end"]))}) {tpill(t)}' for q, s_, e_, t, _ in subs) + '</p>']
        if ev:
            lines.append(f'<p><b>{T("इस वर्ष कुंडली चिह्नित करती है", "The chart marks this year")}:</b> ' + '; '.join(f'{T(*kind(kd))} ({rng(w["start"], w["end"])})' for kd, w in ev[:6]) + '</p>')
        if sat: lines.append(f'<p><b>{T("शनि", "Saturn")}:</b> {P(*sat)}</p>')
        lines.append(f'<p class="small"><b>{T("वर्ष का अंक", "Personal-year number")} {py}:</b> {P(*PYEAR[py])}</p>')
        yb.append(f'<div class="card"><h3>{lg.d(y["start"])} – {lg.d(y["end"])} · {T("उम्र", "age")} {y["age"]}</h3>{"".join(lines)}</div>')
    ics = f'<p><a class="icsbtn" href="#" data-kv3="ics">{T("मुख्य तिथियाँ कैलेंडर में डाउनलोड करें", "Download a calendar of the key dates")}</a></p>'
    s4 = S('years', 'अगले दस वर्ष, वर्ष-दर-वर्ष', 'The next ten years, year by year',
           f'<p>{P("हर वर्ष आपके जन्मदिन से अगले जन्मदिन तक गिना गया है।", "Each year runs from one birthday to the next.")}</p>' + ''.join(yb) + ics)

    # ---------------------------------------------------------------- 5. numbers, 6. closing notes
    s5 = S('numbers', 'आपके अंक', 'Your numbers', numbers_block(numerology(birth, nm_en, F.LL, F, NOW), T, P, lg))
    rem = []
    for p in sorted(['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn'], key=R.strong)[:2]:
        rem.append(f'<li><b>{T(*X_PL(p))}</b> ({T("आपकी कुंडली का कमज़ोर ग्रह", "a weak planet in your chart")}): {P(*X.REMEDY[p])}</li>')
    close = (f'<p>{P("कुंडली प्रवृत्ति बताती है, भाग्य की मोहर नहीं। कठिन पक्ष पहले से जानने का लाभ यह है कि आप उनकी तैयारी कर सकते हैं; अच्छे पक्ष जानने का लाभ यह है कि अवसर आने पर आप उसे पहचान सकें।", "The chart shows tendencies, not a seal of fate. Knowing the hard parts in advance lets you prepare for them; knowing the good parts lets you recognise a chance when it comes.")}</p>'
             f'<h3>{T("दो सादे अभ्यास", "Two simple practices")}</h3><ul>{"".join(rem)}</ul>'
             f'<p class="note">{P("रत्न: यह डायरी कोई रत्न नहीं सुझाती। रत्न ग्रह के पूरे प्रभाव को बढ़ाता है, अच्छे और बुरे दोनों को।", "Gemstones: this diary does not recommend one. A stone strengthens a planet’s whole effect, good and bad.")}</p>')
    s6 = S('closing', 'अंत में', 'Closing notes', close)
    meth = (f'<p>{P("यह डायरी नियमों से बनती है, किसी एआई से नहीं: एक ही जन्म-विवरण से हर बार वही डायरी। ग्रह-स्थिति स्विस एफेमेरिस से (लाहिरी अयनांश, पूर्ण-राशि भाव); दशा विंशोत्तरी। हर पक्ष का स्तर आपकी कुंडली की तुलना बहुत-सी कुंडलियों के सामान्य स्तर से करके तय होता है।", "This diary is made by rules, not by an AI: the same birth details always give the same diary. Planet positions come from the Swiss Ephemeris (Lahiri ayanamsa, whole-sign houses); periods are Vimshottari. Each area’s level compares your chart with the usual range across many charts.")}</p>'
            f'<p>{P(CONSULT[0], CONSULT[1])}</p><p class="small">{P(DISC_HI, DISC_EN)}</p><p class="small">© kundali.lifebook</p>')
    s7 = S('method', 'यह डायरी कैसे बनी', 'How this diary was made', meth)

    toc_items = [('you', ('आप कौन हैं', 'Who you are')), ('chapters', ('जीवन के अध्याय', 'The chapters of your life')), ('areas', ('जीवन का हर पक्ष', 'Every part of your life')),
                 ('years', ('अगले दस वर्ष', 'The next ten years')), ('numbers', ('आपके अंक', 'Your numbers')), ('closing', ('अंत में', 'Closing notes')), ('method', ('यह डायरी कैसे बनी', 'How this diary was made'))]
    toc = f'<div class="sec toc"><h3>{T("इस डायरी में", "In this diary")}</h3><ol>' + ''.join(f'<li><a href="#{k}">{T(*t)}</a></li>' for k, t in toc_items) + '</ol></div>'
    body = cover + glance + janma + toc + s1 + s2 + s3 + s4 + s5 + s6 + s7
    html = page(_x(T(f'{nm_hi} · जीवन-डायरी', f'{nm_en} · The Life Diary')), body, 'en' if (L == 'en' or is_hl) else 'hi')
    if is_hl:
        from ..v7.authentic import hi_to_hinglish
        html = hi_to_hinglish(html)
    return html
