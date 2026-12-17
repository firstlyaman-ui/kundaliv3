"""The Life Diary: everything the kundali says, told in plain words as one long letter.

Built on its own: it reads the chart facts and the timing engine directly and writes every sentence from its own
text library (diary_text). It borrows no text, verdicts or section layout from the Life Book or the Complete Kundali.

The way it reads follows how leading astrologers write a life reading: each chapter answers one question in
connected paragraphs (the answer first, then what it gives you, then the hard side said plainly, then when, then what
helps), and the chart reasons stand apart in a short note for anyone who wants to check them. No scores, no
strong/weak labels, no charts or tables."""
from ..log import skipped as _skipped
import html as _h
import datetime as dt
from . import diary_text as D
from .style import page
from ..engine import LORD

KENDRA, TRIKONA, DUSTHANA, UPACHAYA = (1, 4, 7, 10), (1, 5, 9), (6, 8, 12), (3, 6, 10, 11)
SEVEN = ('Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn')

CSS = """<style>
.dy h2.h{font-size:var(--f-h1);margin:1mm 0 3mm;border:0}
.dy .chapno{font:600 var(--f-cap) var(--sans);letter-spacing:.12em;text-transform:uppercase;color:var(--muted);margin:10mm 0 0}
.dy .lead{font:400 var(--f-h3)/1.5 var(--serif);color:var(--ink);margin:0 0 4mm}
.dy p{margin:0 0 3.2mm;line-height:1.62}
.dy h3{font-size:var(--f-body);text-transform:none;letter-spacing:0;margin:5mm 0 1.5mm;color:var(--ink)}
.dy .whyc{border-left:3px solid var(--line);padding:1mm 0 1mm 4mm;margin:4mm 0}
.dy .whyc b{color:var(--ink)}
.dy .help{background:var(--card);border-radius:10px;padding:3.5mm 4.5mm;margin:4mm 0;line-height:1.6}
.dy .letter p{font-family:var(--serif);font-size:var(--f-h3);line-height:1.55}
.dy .sign{font-style:italic;margin-top:5mm}
.dy .yr{margin:0 0 5mm;break-inside:avoid}
.dy .yr h3{margin:0 0 1mm}
.dy .toc ol{columns:2;column-gap:10mm}
@media print{.dy .chapter{break-before:page}}
</style>"""


def _x(s): return _h.escape(str(s), quote=False)


def render(inp, L, now, E, F, R=None, *, preview=False):
    from ..v7.report_v7 import Lang
    from ..disclaimer import DISC_EN, DISC_HI, CONSULT
    is_hl = L == 'hl'
    lg = Lang('hi' if is_hl else L); T, P = lg.t, lg.p
    _uses = {}
    def turn(entry, key):
        """Wordings used in turn: a list of (hindi, english) pairs gives the next one each time `key` comes up."""
        if not isinstance(entry, list): return entry
        _uses[key] = _uses.get(key, -1) + 1
        return entry[_uses[key] % len(entry)]
    HI, EN = Lang('hi'), Lang('en')
    birth = E['birth']; NOW = E['now']
    nm_en = inp['name_en']; nm_hi = inp.get('name_hi') or nm_en
    name = _x(nm_en if L == 'en' else T(nm_hi, nm_en))
    first_hi, first_en = _x(nm_hi.split()[0]), _x(nm_en.split()[0])

    # ---------------------------------------------------------------- small helpers (all text travels as (hi, en) pairs)
    def J(*pairs, sep=' '):
        ps = [p for p in pairs if p and (p[0] or p[1])]
        return (sep.join(p[0] for p in ps), sep.join(p[1] for p in ps))

    def fmt(pair, **kw):
        return (pair[0].format(**{k: v[0] for k, v in kw.items()}), pair[1].format(**{k: v[1] for k, v in kw.items()}))

    def cap(pair): return (pair[0], pair[1][:1].upper() + pair[1][1:] if pair[1] else pair[1])
    def para(pair, cls=''): return (f'<p class="{cls}">' if cls else '<p>') + P(*pair) + '</p>' if pair and pair[1] else ''
    def pn(p): return D.PL[p]
    def num(n): return (str(n), str(n))
    def age(d): return max(0, int((d - birth).days / 365.2425))
    def ymp(d): return (HI.ym(d), EN.ym(d))
    def rng(a, b):
        A, B = ymp(a), ymp(b)
        return A if (a.year, a.month) == (b.year, b.month) else (f'{A[0]} से {B[0]}', f'{A[1]} to {B[1]}')
    def andlist(items):
        items = [i for i in items if i and i[1]]
        if not items: return ('', '')
        if len(items) == 1: return items[0]
        return (', '.join(i[0] for i in items[:-1]) + ' और ' + items[-1][0], ', '.join(i[1] for i in items[:-1]) + ' and ' + items[-1][1])
    def semis(items):
        items = [i for i in items if i and i[1]]
        return (' तथा '.join(i[0] for i in items), '; '.join(i[1] for i in items))
    def subname(p, r=None):
        e = pn(p)[1]; e = e if e.startswith('the ') else 'the ' + e
        return (f'{pn(p)[0]} का उप-काल' + (f' ({r[0]})' if r else ''), f'{e} sub-period' + (f' ({r[1]})' if r else ''))
    def houses_of(p): return [h for h in range(1, 13) if F.lord(h) == p]

    def strength(p):
        if p in SEVEN: return F.strong(p)
        h = F.P[p]['house']
        return 0.5 if h in UPACHAYA else -0.5 if h in DUSTHANA else 0

    def tone(p):
        """how a planet's period feels for this chart: good, mixed or hard (used to choose words, never printed as a label)"""
        if p in ('Rahu', 'Ketu'):
            h = F.P[p]['house']
            s = 0.6 * strength(LORD[F.P[p]['sign']]) + (1 if h in UPACHAYA else -1 if h in (8, 12) else 0)
        else:
            fn = F.fn.get(p, 'neutral')
            s = {'yogakaraka': 2, 'benefic': 1, 'neutral': 0, 'malefic': -1}[fn] + 0.6 * strength(p)
            if F.P[p]['house'] in DUSTHANA and fn != 'yogakaraka' and not any(h in DUSTHANA for h in houses_of(p)): s -= 0.7
        return ('good' if s >= 1.2 else 'hard' if s <= -0.8 else 'mixed'), s

    def placed(p):
        h = F.P[p]['house']; dg = F.P[p]['dig']
        bits = [cap(fmt(('{p} आपकी कुंडली के उस हिस्से में बैठा है जो {h} का है।', '{p} sits in the part of your chart that deals with {h}.'), p=pn(p), h=D.HOUSE[h]))]
        if p not in ('Rahu', 'Ketu'):
            bits.append(turn(D.DIG.get(dg, D.DIG['neutral']), ('dig', dg)))
            if dg == 'debilitated' and F.nb(p): bits.append(D.NB)
            if F.P[p].get('combust'): bits.append(turn(D.COMBUST, 'combust'))
            if F.P[p].get('retro') and p not in ('Sun', 'Moon'): bits.append(D.RETRO)
        return J(*bits)

    # ---------------------------------------------------------------- timing material from the engine
    WIN = []
    for src in ('allw', 'fam'):
        for kd, ws in (E.get(src) or {}).items():
            WIN += [(kd, w) for w in ws]
    WIN += [('income', w) for w in (E.get('inc') or [])] + [('lean', w) for w in (E.get('lean') or [])] + [('health', w) for w in (E.get('hwins') or [])]
    WIN.sort(key=lambda x: x[1]['start'])
    def wins(kinds, past, n, conf=('high', 'medium')):
        ws, seen = [], set()
        for k, w in WIN:                             # one line per date: the same stretch is not listed twice under two names
            if k in kinds and (w['end'] <= NOW if past else w['end'] > NOW) and w.get('conf') in conf and w['start'] not in seen:
                seen.add(w['start']); ws.append((k, w))
        return ws[-n:] if past else ws[:n]
    SUB = sorted([(k, v[0], v[1]) for k, v in F.T.items() if len(k) == 2], key=lambda x: x[1])
    MDS = sorted([(k[0], v[0], v[1]) for k, v in F.T.items() if len(k) == 1], key=lambda x: x[1])

    # ---------------------------------------------------------------- one life area, written as an essay
    def moon_score():
        sc = strength('Moon') + 0.3 * F.house_score(4)
        if any(F.P[p]['sign'] == F.P['Moon']['sign'] for p in ('Saturn', 'Rahu', 'Ketu')): sc -= 1.5
        if F.P['Moon']['house'] in DUSTHANA: sc -= 1
        if F.P['Jupiter']['sign'] == F.P['Moon']['sign'] or 'Jupiter' in [q for q in SEVEN if F.P['Moon']['house'] in F.aspects(q)]: sc += 0.8
        return sc

    def bond_score(h, karp): return F.house_score(h) + 0.4 * strength(karp)

    def area_lean(key):
        _, hs, kar, _ = D.AREAS[key]
        if key == 'mind': return moon_score()
        if key == 'family': return (bond_score(4, 'Moon') + bond_score(9, 'Sun') + bond_score(3, 'Mars')) / 3
        if key == 'education': return 0.5 * F.house_score(5) + 0.3 * F.house_score(4) + 0.4 * (strength('Mercury') + strength('Jupiter')) / 2
        return sum(F.house_score(h) for h in hs) / len(hs) + 0.4 * strength(kar)

    def hard_points(key):
        _, hs, kar, A = D.AREAS[key]
        out = []
        h0 = hs[0]; Lh = F.lord(h0); at = F.P[Lh]['house']
        if key in ('mind', 'family'): h0, Lh, at = 0, 'Moon', 0   # read through the Moon and the three bonds, not one house
        bad = [p for p in F.occ(h0) if p in ('Saturn', 'Mars', 'Rahu', 'Ketu') and h0 not in UPACHAYA] if h0 else []
        if len(bad) >= 2:
            out.append(fmt(('{h} वाले हिस्से में {ps} बैठे हैं; दो कठिन ग्रह साथ होने से यह हिस्सा बार-बार दबाव में आता है।', '{ps} both sit in the part of your chart for {h}; two hard planets together put this part of life under repeated pressure.'),
                           h=D.HOUSE_SHORT[h0], ps=andlist([pn(p) for p in bad])))
        if at in DUSTHANA and h0 not in DUSTHANA:
            out.append(fmt(('इसका स्वामी ग्रह {h} वाले कठिन हिस्से में गया है, इसलिए {A} के मामले में रुकावट, देरी या नुक़सान के दौर आते हैं।', 'Its ruling planet has gone into the difficult part of the chart for {h}, so {A} goes through phases of obstruction, delay or loss.'),
                           h=D.HOUSE_SHORT[at], A=A))
        if h0 and F.P[Lh]['dig'] == 'debilitated' and not F.nb(Lh):
            out.append(fmt(('इसका स्वामी {p} अपनी सबसे कमज़ोर अवस्था में है और उसे कोई सहारा नहीं मिलता, इसलिए यहाँ का फल अपने-आप नहीं आता।', 'Its ruler, {p}, is at its weakest with nothing to prop it up, so results here do not come on their own.'), p=pn(Lh)))
        if h0 and F.P[Lh].get('combust') and Lh != 'Sun':
            out.append(fmt(('इसका स्वामी {p} सूर्य के बहुत पास है, इसलिए आपकी मेहनत का श्रेय दूसरों को जा सकता है।', 'Its ruler, {p}, is very close to the Sun, so the credit for your effort can go to others.'), p=pn(Lh)))
        if kar in SEVEN and strength(kar) <= -1.5:
            out.append(cap(fmt(('{p}, जो स्वभाव से इस विषय का ग्रह है, आपकी कुंडली में दबा हुआ है; इसलिए यह हिस्सा जितना दिखता है उससे अधिक मेहनत माँगता है।', '{p}, the planet that naturally stands for this, is held down in your chart; so this part of life asks for more effort than it seems.'), p=pn(kar))))
        if key == 'marriage':
            m = F.manglik()
            if m.get('strength') == 'full':
                out.append(('मंगल ऐसी जगह है जो विवाह में गरमी, बहस और जल्दबाज़ी लाती है (जिसे "मांगलिक" कहते हैं), और कुंडली में इसे शांत करने वाला कोई योग नहीं है। साथी का स्वभाव मिलाकर ही विवाह करें।',
                            'Mars sits where it brings heat, arguments and haste into marriage (what is called being "manglik"), and nothing in the chart cools it. Marry only after matching temperaments carefully.'))
            if F.P['Venus']['house'] in DUSTHANA:
                out.append(('शुक्र, जो प्रेम का ग्रह है, कठिन हिस्से में है: प्यार में चोट, देरी या छिपी बातें आ सकती हैं।', 'Venus, the planet of love, sits in a difficult part of the chart: hurt, delay or secrets can come into love.'))
        if key == 'mind':
            with_moon = [p for p in ('Saturn', 'Rahu', 'Ketu') if F.P[p]['sign'] == F.P['Moon']['sign']]
            if with_moon:
                many = len(with_moon) > 1
                out.append(fmt(('चंद्रमा के साथ {ps} {v}: मन पर भारीपन, डर या बेचैनी की परत चढ़ सकती है, विशेषकर इन ग्रहों के दौर में।', '{ps} {v} with the Moon: a layer of heaviness, fear or restlessness can settle on the mind, especially in the periods of these planets.'),
                               ps=cap(andlist([pn(p) for p in with_moon])), v=('बैठे हैं', 'sit') if many else ('बैठा है', 'sits')))
            if F.P['Moon']['house'] in DUSTHANA:
                out.append(('चंद्रमा कुंडली के कठिन हिस्से में है: मन चिंता को जल्दी पकड़ता है और देर से छोड़ता है।', 'The Moon sits in a difficult part of the chart: the mind picks up worry quickly and lets go of it slowly.'))
        if key == 'money' and F.P[F.lord(12)]['house'] in (2, 11):
            out.append(('ख़र्च का स्वामी ग्रह कमाई और बचत वाले हिस्से में बैठा है: जितना आता है, उसका बड़ा हिस्सा किसी न किसी रास्ते निकल जाता है।', 'The planet of expenses sits in the part of your chart for earning and saving: a large share of what comes in finds a way out.'))
        if key == 'health' and F.strong(F.LL) <= -1:
            out.append(('आपकी कुंडली का मुख्य ग्रह (लग्न का स्वामी) दबा हुआ है: परंपरा इसे दिनचर्या पर विचार का संकेत मानती है, रोग-प्रतिरोध का माप नहीं।', 'The main planet of your chart (the ruler of the rising sign) is held down: tradition treats this as a prompt to reflect on routine, not a measure of immunity.'))
        return out[:4]

    def li(items): return '<ul>' + ''.join(f'<li>{P(*i)}</li>' for i in items) + '</ul>' if items else ''

    def timing(key):
        """returns HTML: the dated past, the windows ahead and the long stretches, as short lists"""
        kinds = D.AREA_KINDS.get(key, ())
        out = []
        past = wins(kinds, True, 3)
        if past:
            out.append(para(turn(D.LOOK_BACK, 'look_back'))
                       + li([fmt(('{r} (उम्र {a}): {k}', '{r} (age {a}): {k}'), r=rng(w['start'], w['end']), a=num(age(w['mid'])), k=D.KIND[k]) for k, w in past]))
        fut = wins(kinds, False, 9, conf=('high', 'medium', 'low'))
        near = [(k, w) for k, w in fut if w['start'] <= NOW + dt.timedelta(days=365 * 15)]
        if fut and not near:
            out.append(para(('अगले पंद्रह साल में इसके लिए कोई तीखी तारीख़ नहीं दिखती; नीचे लिखे लंबे दौर ही इस विषय को आगे लाते हैं।', 'No sharp date shows for this in the next fifteen years; the longer stretches below are what move it forward.')))
        fut = near[:3]
        if fut:
            def how(w): return {'high': ('सबसे साफ़ संकेत', 'the clearest sign'), 'medium': ('संभावित', 'likely')}.get(w.get('conf'), ('हल्का संकेत', 'a lighter sign'))
            out.append(para(('आगे के समय जो कुंडली इस विषय के लिए चिह्नित करती है:', 'The times ahead the chart marks for this:'))
                       + li([fmt(('{r} (उम्र {a}): {k}, {c}', '{r} (age {a}): {k}, {c}'), r=rng(w['start'], w['end']), a=num(age(w['mid'])), k=D.KIND[k], c=how(w)) for k, w in fut]))
        _, hs, kar, _ = D.AREAS[key]
        sup = []
        for k, a, b in SUB:
            p = k[-1]
            if b <= NOW or a > NOW + dt.timedelta(days=365 * 12): continue
            if (p == kar or any(h in hs for h in houses_of(p)) or F.P[p]['house'] in hs) and tone(p)[0] != 'hard':
                sup.append((p, a, b))
        if sup:
            out.append(para(J(J(('जो लंबे दौर इस विषय को आगे लाते हैं:', 'The longer stretches that bring this forward:'),
                                andlist([subname(p, rng(a, b)) for p, a, b in sup[:3]])), ('।', '.'), sep='')))
        return ''.join(out)

    HP = {}
    SHARED = {'mind': 'mind', 'education': 'education', 'career': 'career', 'money': 'money', 'marriage': 'marriage',
              'children': 'children', 'health': 'health', 'home': 'property', 'conflict': 'conflict', 'foreign': 'foreign', 'faith': 'spirit'}
    TIER_OF = {'very strong': 0, 'strong': 0, 'mixed': 1, 'weak': 2, 'hard': 2}

    def essay(key, extra=None, core=None, why=None):
        q, hs, kar, A = D.AREAS[key]
        sc = area_lean(key)
        tier = 0 if sc >= 1.6 else 2 if sc <= -0.6 else 1
        shared = SHARED.get(key)
        if R is not None and shared:   # the same part of life reads the same way in every report
            tier = TIER_OF.get(R.area(shared)['level'], tier)
        hp = hard_points(key)
        if tier == 2 and not hp:
            hp = [('कुल मिलाकर इस हिस्से को सामान्य से कम सहारा है: इस पर असर डालने वाले ग्रह इसके पक्ष से अधिक इसके विरोध में हैं।', 'Overall this part of the chart gets less support than usual: the planets that rule it and look at it work more against it than for it.')]
        tier = max(tier, 1 if hp else 0, 2 if len(hp) >= 3 else 0)   # the opening answer never contradicts the hard side below it
        if preview: return tier, ''
        HP[key] = hp
        h0 = hs[0]; Lh = F.lord(h0)
        sgn = (F.lag + h0 - 1) % 12
        body = [para(D.ANSWER[key][tier], 'lead')]
        occ = F.occ(h0)
        asp = [p for p in F.aspected_by(h0) if p not in occ and p in D.ASPECT]
        body += core if core is not None else house_paras(h0, A)
        if extra: body += extra
        return tier, finish(key, body, tier, h0, Lh, sgn, occ, asp, kar, why)

    def house_paras(h0, A):
        Lh = F.lord(h0); sgn = (F.lag + h0 - 1) % 12
        out = [para(J(fmt(('आपकी कुंडली में यह हिस्सा {s} राशि में पड़ता है, जो इसे यह स्वभाव देती है: {st}।', 'In your chart this part of life falls in {s}, which gives it this character: {st}.'), s=D.SIGN[sgn], st=D.SIGN_STYLE[sgn]),
                           fmt(('इसका स्वामी ग्रह {p} है।', 'The planet that rules it is {p}.'), p=pn(Lh)), placed(Lh), cap(fmt(D.LINK[F.P[Lh]['house']], A=A))))]
        occ = F.occ(h0)
        asp = [p for p in F.aspected_by(h0) if p not in occ and p in D.ASPECT]
        if occ: p3 = J(*[cap(fmt(D.OCC[p], A=A)) for p in occ[:3]], *[D.ASPECT[p] for p in asp[:2]])
        else: p3 = J(turn(D.EMPTY, 'empty'), *[D.ASPECT[p] for p in asp[:2]])
        out.append(para(p3))
        return out

    def finish(key, body, tier, h0, Lh, sgn, occ, asp, kar, why_over=None):
        hp = HP[key]
        body.append(f'<h3>{T("कठिन पक्ष, सीधे शब्दों में", "The hard side, plainly")}</h3>'
                    + para(J(*hp) if hp else turn(D.NO_KNOT, 'no_knot')))
        tm = timing(key)
        if tm: body.append(f'<h3>{T("कब", "When")}</h3>' + tm)
        body.append(f'<div class="help"><b>{T("क्या मदद करता है", "What helps")}</b><br>{P(*D.HELP[key])}</div>')
        why = [fmt(('{n}वाँ भाव, {s} राशि; स्वामी {p}, {h} वाले हिस्से में', 'house {n}, {s}; its ruler {p} sits in the part for {h}'), n=num(h0), s=D.SIGN[sgn], p=pn(Lh), h=D.HOUSE_SHORT[F.P[Lh]['house']])]
        if occ: why.append(fmt(('भीतर: {ps}', 'inside: {ps}'), ps=andlist([pn(p) for p in occ])))
        if asp: why.append(fmt(('दृष्टि: {ps}', 'looked at by: {ps}'), ps=andlist([pn(p) for p in asp])))
        why.append(fmt(('स्वभाव से इसका ग्रह: {p}', 'its natural planet: {p}'), p=pn(kar)))
        if why_over: why = why_over
        body.append(f'<p class="whyc small"><b>{T("कुंडली यह क्यों कहती है", "Why the chart says this")}:</b> {P(*J(J(*why, sep="; "), ("।", "."), sep=""))}</p>')
        return ''.join(body)

    # ---------------------------------------------------------------- special passages for some chapters
    def career_extra():
        from ..career import find as _career
        c = [t['planet'] for t in _career(F.c)['top'] if t['planet'] in D.FIELDS] or list(dict.fromkeys([F.lord(10)] + F.occ(10)))
        side = (E.get('jvb') or {}).get('side')
        jb = {'business': ('कुंडली नौकरी से अधिक अपने काम या व्यापार की ओर झुकती है; पर शुरुआत अनुभव लेकर ही करें।', 'The chart leans towards your own work or business rather than a job; but start only after gaining experience.'),
              'job': ('कुंडली अपने व्यापार से अधिक नौकरी या किसी संस्था में काम की ओर झुकती है; वहाँ आप ऊँचे पद तक जा सकते हैं।', 'The chart leans towards a job or working within an organisation rather than your own business; there you can rise to a senior position.')}.get(side,
             ('कुंडली नौकरी और अपने काम दोनों को खुला रखती है; पहले नौकरी में अनुभव, फिर अपना काम, आपके लिए सुरक्षित क्रम है।', 'The chart keeps both a job and your own work open; experience in a job first, then your own work, is the safe order for you.'))
        return [f'<h3>{T("आपके लिए कौन-सा काम", "The work that suits you")}</h3>' + para(J(fmt(('कुंडली इन क्षेत्रों की ओर इशारा करती है: {f}।', 'The chart points to these fields: {f}.'), f=J(*[D.FIELDS[p] for p in c[:3]], sep='; ')), jb))]

    def marriage_extra():
        s7 = (F.lag + 6) % 12; L7 = F.lord(7)
        occ7 = F.occ(7)[:2]
        bits = [D.PARTNER_PL[p] for p in occ7] if occ7 else [fmt(('आपका साथी स्वभाव से {d} होगा।', 'Your partner is likely to be {d} by nature.'), d=D.PARTNER_SIGN[s7])]   # planets inside the 7th speak louder than its sign
        bits.append(fmt(('मुलाक़ात या रिश्ता बनने का सबसे संभावित रास्ता: {m}।', 'The most likely way you meet, or the match forms: {m}.'), m=D.MEET[F.P[L7]['house']]))
        return [f'<h3>{T("आपका साथी कैसा होगा", "What your partner will be like")}</h3>' + para(J(*bits))]

    def money_extra():
        L2, L11, L12 = F.lord(2), F.lord(11), F.lord(12)
        bits = [cap(fmt(('कमाई का ग्रह {p} {h} वाले हिस्से में है, इसलिए आमदनी का रास्ता वहीं से खुलता है।', 'The planet of income, {p}, sits in the part for {h}, so that is where your income opens up from.'), p=pn(L11), h=D.HOUSE[F.P[L11]['house']])),
                fmt(('बचत का ग्रह {p} {h} वाले हिस्से में है।', 'The planet of savings, {p}, sits in the part for {h}.'), p=pn(L2), h=D.HOUSE[F.P[L2]['house']]),
                fmt(('और सबसे बड़े ख़र्च {h} से जुड़े रहते हैं, क्योंकि ख़र्च का ग्रह {p} वहीं बैठा है।', 'And your biggest expenses are tied to {h}, because the planet of expenses, {p}, sits there.'), h=D.HOUSE[F.P[L12]['house']], p=pn(L12))]
        ys = [y for y, _ in F.yogas()]
        if 'dhana' in ys or 'lakshmi' in ys:
            bits.append(('कुंडली में धन जोड़ने वाले ग्रह-योग हैं: जिन वर्षों में इनके ग्रहों का दौर चलता है, उनमें संचय साफ़ बढ़ता है।', 'The chart has planet combinations that build wealth: in the years when their planets run, savings grow visibly.'))
        return [f'<h3>{T("पैसा कहाँ से आता है, कहाँ जाता है", "Where money comes from and where it goes")}</h3>' + para(J(*bits))]

    def health_extra():
        parts = [D.BODY[F.lag], D.BODY[(F.lag + 5) % 12]]
        bits = [fmt(('परंपरा में प्रतीक रूप से जुड़े अंग: {b}।', 'Body areas symbolically associated in this tradition: {b}.'), b=andlist(parts)), ('ये चिकित्सकीय जोखिम नहीं हैं।', 'These are not medical risk indicators.')]
        return [para(J(*bits))]

    def family_extra():
        out = []
        for h, karp, lab, A in ((4, 'Moon', ('माँ', 'Your mother'), ('माँ', 'your bond with your mother')), (9, 'Sun', ('पिता', 'Your father'), ('पिता', 'your bond with your father')),
                                (3, 'Mars', ('भाई-बहन', 'Brothers and sisters'), ('भाई-बहन', 'your bond with your siblings'))):
            Lh = F.lord(h); s = F.house_score(h) + 0.4 * strength(karp)
            mood = (('यह रिश्ता सहारे वाला है।', 'This bond is a support.') if s >= 1.4 else ('इस रिश्ते में दूरी, सेहत की चिंता या खिंचाव आता है।', 'This bond carries distance, worry over health, or strain.') if s <= -0.6
                    else ('इस रिश्ते में अपनापन और खिंचाव दोनों हैं।', 'This bond has both warmth and friction.'))
            out.append(f'<h3>{T(*lab)}</h3>' + para(J(mood, J(fmt(('इस रिश्ते का ग्रह {p} {h} वाले हिस्से में है, ', 'The planet of this bond, {p}, sits in the part for {h}, '), p=pn(Lh), h=D.HOUSE_SHORT[F.P[Lh]['house']]),
                                                     fmt(D.LINK[F.P[Lh]['house']], A=A), sep=''))))
        return out

    def facts_of(p):
        bits = [fmt(('{p}: {s} राशि, {h}वाँ भाव', '{p}: {s}, house {h}'), p=pn(p), s=D.SIGN[F.P[p]['sign']], h=num(F.P[p]['house']))]
        return bits

    def mind_core():
        mo = F.P['Moon']
        withm = [q for q in ('Sun', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu') if F.P[q]['sign'] == mo['sign']]
        onm = [q for q in ('Jupiter', 'Saturn', 'Mars') if q not in withm and mo['house'] in F.aspects(q)]
        out = [para(J(D.MOON_SIGN[F.ms], fmt(('आपका जन्म-नक्षत्र है {n}', 'Your birth star is {n}'), n=D.NAK[F.nak]))),
               para(J(fmt(('मन का ग्रह चंद्रमा है।', 'The planet of the mind is the Moon.')), placed('Moon'),
                      ('इसलिए आपकी भावनाएँ सबसे अधिक इन्हीं बातों के इर्द-गिर्द घूमती हैं, और इन्हीं से जुड़ी घटनाएँ मन को सबसे अधिक हिलाती हैं।', 'So your feelings turn most around these matters, and events in this part of life shake your mind the most.')))]
        if withm or onm:
            out.append(para(J(*[D.MOON_WITH[q] for q in withm], *[J(fmt(('{p} आपके चंद्रमा पर भी दृष्टि डालता है।', '{p} also looks at your Moon.'), p=cap(pn(q))), {'Jupiter': ('यह मन को सहारा और समझ देता है।', 'It gives the mind support and good sense.'), 'Saturn': ('यह मन पर बोझ और गंभीरता डालता है।', 'It puts weight and seriousness on the mind.'), 'Mars': ('यह मन में गरमी और अधीरता जोड़ता है।', 'It adds heat and impatience to the mind.')}[q]) for q in onm])))
        why = facts_of('Moon') + ([fmt(('साथ में: {ps}', 'with it: {ps}'), ps=andlist([pn(q) for q in withm]))] if withm else []) + ([fmt(('दृष्टि: {ps}', 'looked at by: {ps}'), ps=andlist([pn(q) for q in onm]))] if onm else [])
        return out, why

    def education_core():
        L5 = F.lord(5)
        out = [para(J(('पढ़ाई और समझ का ग्रह बुध है।', 'The planet of learning and understanding is Mercury.'), placed('Mercury'))),
               para(J(('ज्ञान और गहरी समझ का ग्रह गुरु है।', 'The planet of wisdom and deeper understanding is Jupiter.'), placed('Jupiter'))),
               para(fmt(('बुद्धि और पढ़ाई वाले हिस्से का स्वामी {p} {h} वाले हिस्से में है; आपकी पढ़ाई का फल सबसे अधिक वहीं काम आता है।', 'The ruler of the part of your chart for intelligence and study, {p}, sits in the part for {h}; that is where your learning pays off most.'), p=pn(L5), h=D.HOUSE[F.P[L5]['house']]))]
        return out, facts_of('Mercury') + facts_of('Jupiter') + [fmt(('5वें भाव का स्वामी: {p}', 'ruler of house 5: {p}'), p=pn(L5))]

    def health_core():
        L6 = F.lord(6)
        occ = list(dict.fromkeys(F.occ(1) + F.occ(6) + F.occ(8)))
        out = [para(J(fmt(('आपके शरीर का ग्रह, यानी उदय राशि का स्वामी, {p} है।', 'The planet of your body, the ruler of your rising sign, is {p}.'), p=pn(F.LL)), placed(F.LL),
                      ('यह एक पारंपरिक प्रतीक है; इससे ताक़त या ठीक होने की गति का अनुमान नहीं लगाया जा सकता।', 'This is a traditional symbol, not a measure of stamina or recovery.'))),
               para(fmt(('रोग वाले हिस्से का स्वामी {p} {h} वाले हिस्से में है; यह पारंपरिक संबंध है, बीमारी का कारण नहीं।', 'The ruler of the part of the chart for illness, {p}, sits in the part for {h}; this is a traditional association, not a cause of illness.'), p=pn(L6), h=D.HOUSE[F.P[L6]['house']]))]
        parts = [D.BODY[F.lag], D.BODY[(F.lag + 5) % 12]]
        bits = [fmt(('परंपरा में प्रतीक रूप से जुड़े अंग: {b}।', 'Body areas symbolically associated in this tradition: {b}.'), b=andlist(parts)), ('ये चिकित्सकीय जोखिम नहीं हैं।', 'These are not medical risk indicators.')]
        out.append(para(J(*bits)))
        return out, facts_of(F.LL) + [fmt(('6ठे भाव का स्वामी: {p}', 'ruler of house 6: {p}'), p=pn(L6))] + ([fmt(('1, 6, 8 भाव में: {ps}', 'in houses 1, 6 and 8: {ps}'), ps=andlist([pn(q) for q in occ]))] if occ else [])

    def family_core():
        return family_extra(), [fmt(('{n}वें भाव का स्वामी {p}, {h}वें भाव में', 'ruler of house {n}, {p}, in house {h}'), n=num(h), p=pn(F.lord(h)), h=num(F.P[F.lord(h)]['house'])) for h in (4, 9, 3)]

    EXTRA = {'career': career_extra, 'marriage': marriage_extra, 'money': money_extra}
    CORE = {'mind': mind_core, 'education': education_core, 'health': health_core, 'family': family_core}

    chapters, tiers = [], {}
    for key in D.AREA_ORDER:
        core, why = CORE[key]() if not preview and key in CORE else (None, None)
        tier, html = essay(key, EXTRA[key]() if not preview and key in EXTRA else None, core, why)
        tiers[key] = tier
        chapters.append((key, D.AREAS[key][0], html))

    # ---------------------------------------------------------------- the person
    you = [para(D.LAGNA[F.lag], 'lead'),
           para(J(fmt(('आपकी कुंडली का मुख्य ग्रह, यानी उदय राशि का स्वामी, {p} है।', 'The main planet of your chart, the ruler of your rising sign, is {p}.'), p=pn(F.LL)), placed(F.LL),
                  cap(fmt(D.LINK[F.P[F.LL]['house']], A=('आपके जीवन की दिशा', 'the direction of your life'))))),
           f'<h3>{T("आपका सूर्य: आत्मविश्वास और पिता", "Your Sun: confidence and father")}</h3>',
           para(J(placed('Sun'), cap(fmt(D.LINK[F.P['Sun']['house']], A=('आत्मविश्वास', 'your confidence')))))]
    sec_you = ('you', ('मैं कौन हूँ, सच में?', 'Who am I, really?'), ''.join(you))

    # ---------------------------------------------------------------- the opening letter (free preview)
    strongest = max(SEVEN, key=strength)
    knot = max(D.AREA_ORDER, key=lambda k: (tiers[k], -area_lean(k)))
    good = [k for k in D.AREA_ORDER if tiers[k] == 0][:3]
    ys = [y for y, _ in F.yogas()]
    yoga_line = (('आपकी कुंडली की सबसे ख़ास बात यह है कि एक कमज़ोर ग्रह को दूसरा ग्रह सहारा देता है: शुरुआत कठिन, फिर पक्की बढ़त।', 'The most striking thing in your chart is a weak planet propped up by another: a hard start, then a firm rise.') if 'neechabhanga' in ys
                 else ('आपकी कुंडली में पद और ऊँचाई देने वाले ग्रह-योग हैं: सही दौर में आप अपनी शुरुआत से कहीं ऊपर जाते हैं।', 'Your chart has planet combinations for rising in position: in the right periods you go well beyond where you started.') if 'raja' in ys
                 else ('आपकी कुंडली में मुसीबत के बाद उठने का योग है: जो दूसरों को गिराता है, वह आपको आगे बढ़ा देता है।', 'Your chart has a pattern of rising after trouble: what knocks others down tends to push you forward.') if 'viparita' in ys
                 else ('', ''))
    curmd = [m for m in MDS if m[1] <= NOW < m[2]]
    cur_line = ('', '')
    if curmd:
        p, a, b = curmd[0]
        cur_line = J(fmt(('अभी आपके जीवन में {p} का बड़ा अध्याय चल रहा है, {a} से {b} तक।', 'Right now the {p} chapter of your life is running, from {a} to {b}.'), p=pn(p), a=num(a.year), b=num(b.year)), turn(D.PERIOD_TONE[tone(p)[0]], ('ptone', tone(p)[0])))
    sh = houses_of(strongest)
    lt = [para((f'प्रिय {first_hi},', f'Dear {first_en},')),
          para(J(fmt(('आपकी कुंडली में सबसे बड़ा सहारा {p} है, जो {h} की देखभाल करता है।', 'The biggest support in your chart is {p}, which looks after {h}.'), p=pn(strongest),
                     h=andlist([D.HOUSE_SHORT[h] for h in sh]) if sh else ('जीवन के कई हिस्सों', 'many parts of your life')),
                 fmt(('आपके जीवन के सबसे सहज हिस्से हैं: {x}।', 'The easiest parts of your life are {x}.'), x=andlist([D.AREAS[k][3] for k in good])) if good else ('', ''),
                 yoga_line)),
          para(J(('और आपकी कुंडली की सबसे बड़ी गाँठ यहाँ है:', 'And the biggest knot in your chart is this:'), D.ANSWER[knot][tiers[knot]])),
          para(cur_line),
          para(('आगे के पन्नों में हर बात का कारण और समय लिखा है। कुछ भी मीठा करके नहीं लिखा; जो कठिन है, उसे कठिन कहा गया है, ताकि आप उसकी तैयारी कर सकें।', 'The pages that follow give the reason and the timing for each of these. Nothing has been sweetened; what is hard is called hard, so that you can prepare for it.')),
          f'<p class="sign">{T("— आपकी जीवन-डायरी", "— Your Life Diary")}</p>']
    letter = f'<div class="sec letter" id="glance"><h2 class="h">{T("आपके लिए एक पत्र", "A letter for you")}</h2>{"".join(lt)}</div>'

    rect = E.get('rect') or {}
    bt = ((f'आपकी बताई घटनाओं से जन्म-समय जाँचा गया और {E["used"]:%H:%M} प्रयोग हुआ।', f'The birth time was checked against your life events, and {E["used"]:%H:%M} is used.') if rect.get('done') and rect.get('offset')
          else ('जन्म-समय रिकॉर्ड से लिया गया है।', 'The birth time is taken from a record.') if inp.get('time_sure')
          else ('जन्म-समय पक्का नहीं है; समय पर टिकी तारीख़ें कुछ सप्ताह आगे-पीछे हो सकती हैं।', 'The birth time is not confirmed; dates that depend on it can shift by a few weeks.'))
    place = inp.get('place_short_en') or inp.get('place_en', ''); place_hi = inp.get('place_short_hi') or place
    cover = (f'<div class="cover"><div class="brand">kundali.lifebook</div><h1>{T("जीवन-डायरी", "The Life Diary")}</h1><div class="who">{name}</div>'
             f'<div class="meta">{lg.d(birth)} · {birth.hour:02d}:{birth.minute:02d} · {_x(T(place_hi, place))}</div>'
             f'<p class="line">{P("आपकी कुंडली जो कुछ कहती है, एक लंबे पत्र की तरह, सीधी भाषा में।", "Everything your kundali says, written as one long letter, in plain words.")}</p></div>')
    janma = (f'<div class="sec" id="janma"><h2 class="h">{T("जन्म विवरण", "Birth details")}</h2>'
             f'<p>{T("नाम", "Name")}: <b>{name}</b> · {T("जन्म", "Born")}: {lg.d(birth)}, {birth.strftime("%H:%M:%S" if birth.second else "%H:%M")}, {_x(T(place_hi, place))}</p>'
             f'<p>{T("उदय राशि (लग्न)", "Rising sign")}: <b>{T(*D.SIGN[F.lag])}</b> · {T("चंद्र राशि", "Moon sign")}: <b>{T(*D.SIGN[F.ms])}</b></p><p class="small">{P(*bt)}</p></div>')
    from ..trust import boundary_note
    edge = boundary_note(F.c)
    if edge:
        janma += f'<p class="small">{P(*edge)}</p>'
    if preview:
        body = CSS + '<div class="dy">' + cover + letter + janma + '</div>'
        html = page(_x(T(f'{nm_hi} · जीवन-डायरी', f'{nm_en} · The Life Diary')), body, 'en' if (L == 'en' or is_hl) else 'hi')
        if is_hl:
            from ..v7.authentic import hi_to_hinglish
            return hi_to_hinglish(html)
        return html

    # ---------------------------------------------------------------- the chapters of life (main periods)
    lc = [para(('ज्योतिष में जीवन लंबे अध्यायों में चलता है; हर अध्याय एक ग्रह का होता है, और उस ग्रह की आपकी कुंडली में जो भूमिका है, वही उन वर्षों का रंग तय करती है।', 'In astrology a life runs in long chapters; each belongs to one planet, and the role that planet plays in your chart sets the colour of those years.'))]
    for p, a, b in MDS:
        if b <= birth or age(a) >= 90: continue
        a0 = max(a, birth); t = tone(p)[0]
        own = houses_of(p); at = F.P[p]['house']
        when = ('बीता हुआ', 'behind you') if b <= NOW else ('अभी चल रहा', 'running now') if a0 <= NOW else ('आगे', 'ahead')
        mid_age = (age(a0) + age(b)) / 2
        stage = next(s for lo, hi, s in D.STAGE if lo <= mid_age < hi)
        txt = [cap(fmt(('{p} का स्वभाव है: {r}।', '{p} stands for {r}.'), p=pn(p), r=D.PLANET_ROLE[p]))]
        if own: txt.append(fmt(('आपकी कुंडली में यह {h} का स्वामी है और {a} वाले हिस्से में बैठा है; इसलिए इन वर्षों में यही बातें आगे आती हैं।', 'In your chart it rules {h}, and sits in the part for {a}; so these are the matters that come forward in these years.'), h=(' तथा '.join(D.HOUSE_SHORT[h][0] for h in own), ' and also '.join(D.HOUSE_SHORT[h][1] for h in own)), a=D.HOUSE_SHORT[at]))
        else: txt.append(fmt(('आपकी कुंडली में यह {a} वाले हिस्से में बैठा है, इसलिए इन वर्षों में यही बातें आगे आती हैं।', 'In your chart it sits in the part for {a}, so these are the matters that come forward in these years.'), a=D.HOUSE_SHORT[at]))
        txt += [turn(D.PERIOD_TONE[t], ('ptone', t)), stage]
        evs = [(k, w) for k, w in WIN if a0 <= w['mid'] < b and w.get('conf') in ('high', 'medium') and k != 'health'][:5]
        if evs:
            txt.append(J(('इस अध्याय में कुंडली ये मोड़ चिह्नित करती है:', 'The chart marks these turns in this chapter:'),
                         J(andlist([fmt(('{k} ({d})', '{k} ({d})'), k=D.KIND[k], d=ymp(w['mid'])) for k, w in evs]), ('।', '.'), sep='')))
        sub = ''
        if a0 <= NOW < b:
            subs = [(k[-1], s_, e_) for k, s_, e_ in SUB if k[0] == p and e_ > NOW][:4]
            word = {'good': ('इस ग्रह का असर आपके पक्ष में है, इसलिए यह दौर अपेक्षाकृत आसान रहता है', 'this planet works for you, so the stretch runs comparatively easily'),
                    'mixed': ('इस ग्रह का असर मिला-जुला है: कुछ बनता है, कुछ खिसकता है', 'this planet gives mixed results: something gets built, something slips'),
                    'hard': ('इस ग्रह का असर आपके विरुद्ध है, इसलिए यह दौर भारी रहता है; बड़े जोखिम टालें', 'this planet works against you, so the stretch is heavy; avoid big risks')}
            sub = para(('इस अध्याय के भीतर आगे के छोटे दौर:', 'The shorter stretches still ahead inside this chapter:')) + li(
                [fmt(('{p}, {r}: {t}', '{p}, {r}: {t}'), p=cap(pn(q)), r=rng(s_, e_), t=word[tone(q)[0]]) for q, s_, e_ in subs])
        lc.append(f'<div class="yr"><h3>{T(*cap(pn(p)))} · {a0.year}–{b.year} · {T("उम्र", "age")} {age(a0)}–{min(age(b), 90)}{"+" if age(b) > 90 else ""} · {T(*when)}</h3>{para(J(*txt))}{sub}</div>')
    sec_life = ('chapters', ('मेरा जीवन किन अध्यायों में चलता है?', 'What are the chapters of my life?'), ''.join(lc))

    # ---------------------------------------------------------------- proof: dated turns already behind
    pr = [(k, w) for k, w in WIN if w['end'] <= NOW and w.get('conf') == 'high' and k != 'health'][-8:]
    if len(pr) < 4: pr = [(k, w) for k, w in WIN if w['end'] <= NOW and w.get('conf') in ('high', 'medium') and k != 'health'][-8:]
    pf = [para(('ये वे मोड़ हैं जो कुंडली आपके बीते जीवन में चिह्नित करती है। देखिए इनमें से कितने आपके जीवन से मेल खाते हैं: कुछ विवरण परिचित लग सकते हैं, पर ऐसा मेल आगे की तारीख़ों या जन्म-समय की पुष्टि नहीं करता।',
                'These are the turns the chart marks in the life you have already lived. See how many you recognise: a match does not validate future dates or confirm a birth time.'))]
    for k, w in pr:
        pf.append(f'<p>• <b>{P(*rng(w["start"], w["end"]))}</b> ({T("उम्र", "age")} {age(w["mid"])}): {P(*D.KIND[k])}.</p>')
    sec_proof = ('proof', ('कुंडली ने बीते जीवन में क्या दिखाया?', 'What did the chart show in the life already lived?'), ''.join(pf))

    # ---------------------------------------------------------------- the next ten years
    yb = [para(('हर ज्योतिषीय वर्ष सूर्य की जन्म-स्थिति पर एक वापसी से अगली वापसी तक गिना गया है; तारीख़ जन्मदिन से अलग हो सकती है। यहाँ उप-काल का केवल वही हिस्सा दिखाया गया है जो उस वर्ष के भीतर आता है।', 'Each astrological year runs from one sidereal solar return to the next, so its date may differ from the civil birthday. Each sub-period shows only the portion that falls within that year.'))]
    for y in [y for y in (E.get('years') or []) if y['end'] > NOW][:10]:
        grade = (y.get('g') or {}).get('grade', 'average')
        subs = [(k[-1], max(s_, y['start']), min(e_, y['end'])) for k, s_, e_ in SUB if e_ > y['start'] and s_ < y['end']]
        sp = [fmt(('{n}, जिसमें ध्यान {h} पर रहता है', '{n}, when attention goes to {h}'), n=subname(q, (f'{HI.d(s_)} से {HI.d(e_)}', f'{EN.d(s_)} to {EN.d(e_)}')),
                  h=semis([D.HOUSE_SHORT[h] for h in (houses_of(q) or [F.P[q]['house']])][:2])) for q, s_, e_ in subs]
        bits = [turn(D.YEAR_FEEL.get(grade, D.YEAR_FEEL['average']), ('year', grade)), J(('इस वर्ष चलने वाले दौर:', 'The stretches running this year:'), J(semis(sp) if len(sp) < 2 else (' और '.join(x[0] for x in sp), '; and '.join(x[1] for x in sp)), ('।', '.'), sep=''), sep=' ')]
        try:
            d_ = (F.sign_at('Saturn', y['mid']) - F.ms) % 12
            if d_ in D.SATURN_PHASE: bits.append(cap(fmt(('इस वर्ष {x}', 'This year {x}.'), x=D.SATURN_PHASE[d_])))
        except Exception:
            _skipped()
            pass
        ev = [(k, w) for k, w in WIN if y['start'] <= w['mid'] < y['end'] and w.get('conf') in ('high', 'medium')][:4]
        if ev: bits.append(J(('कुंडली इस वर्ष चिह्नित करती है:', 'The chart marks this year:'), J(andlist([fmt(('{k} ({r})', '{k} ({r})'), k=D.KIND[k], r=rng(w['start'], w['end'])) for k, w in ev]), ('।', '.'), sep=''), sep=' '))
        yb.append(f'<div class="yr"><h3>{lg.d(y["start"])} – {lg.d(y["end"])} · {T("उम्र", "age")} {y["age"]}</h3>{para(J(*bits))}</div>')
    yb.append(f'<p><a class="icsbtn" href="#" data-kv3="ics">{T("मुख्य तिथियाँ कैलेंडर में डाउनलोड करें", "Download a calendar of the key dates")}</a></p>')
    sec_years = ('years', ('अगले दस वर्ष क्या लाएँगे?', 'What will the next ten years bring?'), ''.join(yb))

    # ---------------------------------------------------------------- closing
    weak = sorted([p for p in SEVEN if F.fn.get(p) in ('benefic', 'yogakaraka') or p == F.LL], key=strength)[:2]
    cl = [para(('अगर इस डायरी से केवल तीन बातें याद रखनी हों:', 'If you keep only three things from this diary:')),
          f'<p>1. {P(*fmt(("आपका सबसे बड़ा सहारा {p} है; इसके दौर में बड़े क़दम उठाइए।", "Your biggest support is {p}; take your big steps in its periods."), p=pn(strongest)))}</p>',
          f'<p>2. {P(*fmt(("आपकी सबसे बड़ी गाँठ {a} से जुड़ी है; उसे जल्दबाज़ी से नहीं, तैयारी से सँभालिए।", "Your biggest knot is {a}; handle it with preparation, not haste."), a=D.AREAS[knot][3]))}</p>',
          f'<p>3. {P("कठिन वर्ष हमेशा के लिए नहीं होते। हर अध्याय का अंत लिखा है; उसे पहचानिए और उसी के हिसाब से योजना बनाइए।", "Hard years are not for ever. Every chapter has an end date; know it and plan by it.")}</p>',
          f'<h3>{T("दो सादे अभ्यास", "Two simple practices")}</h3>']
    cl += [f'<p><b>{T(*cap(pn(p)))}</b>: {P(*D.REMEDY[p])}</p>' for p in weak]
    cl.append(para(('रत्न: यह डायरी कोई रत्न नहीं सुझाती। रत्न ग्रह के पूरे असर को बढ़ाता है, अच्छे और बुरे दोनों को; पहनना हो तो किसी जानकार को पूरी कुंडली दिखाकर ही पहनें।', 'Gemstones: this diary does not recommend one. A stone strengthens a planet\'s whole effect, good and bad; if you want one, wear it only after an expert has checked your full chart.'), 'small'))
    sec_close = ('closing', ('अंत में', 'In closing'), ''.join(cl))

    meth = [para(('यह डायरी आपके जन्म विवरण और आज की तारीख के आधार पर तय नियमों से बनती है। ग्रहों की स्थिति स्विस एफ़ेमेरिस से (चुना हुआ अयनांश, पूरी राशि को एक भाव मानकर), और जीवन के अध्याय विंशोत्तरी दशा से गिने गए हैं। तारीख़ें वहाँ चुनी गई हैं जहाँ दशा, गोचर और एक दूसरी समय-प्रणाली (योगिनी दशा) एक साथ इशारा करते हैं।',
                  'This diary uses calculation rules, your birth details and the date of the reading. Planet positions come from the Swiss Ephemeris (selected ayanamsa, whole-sign houses), and the chapters of life are counted by Vimshottari dasha. Dates are chosen where the periods, the transits and a second timing system (Yogini dasha) point the same way.')),
            para(bt)]
    from ..trust import settings_html, sensitivity, sensitivity_text
    _sn = sensitivity_text(sensitivity(F.c))
    if _sn: meth.append(para(_sn))
    meth += [f'<h3>{T("गणना की सेटिंग", "Calculation settings")}</h3>', settings_html(F.c, T, P, E.get('opts')),
             f'<p class="small">{P(DISC_HI, DISC_EN)}</p><p class="small">© kundali.lifebook</p>']
    sec_meth = ('method', ('यह डायरी कैसे लिखी गई', 'How this diary was written'), ''.join(meth))

    # ---------------------------------------------------------------- assemble
    parts = [sec_you] + chapters + [sec_life, sec_proof, sec_years, sec_close, sec_meth]
    secs, toc = [], []
    for n, (k, q, h) in enumerate(parts, start=1):
        secs.append(f'<div class="sec chapter" id="{k}"><div class="chapno">{T("अध्याय", "Chapter")} {n}</div><h2 class="h">{T(*q)}</h2>{h}</div>')
        toc.append(f'<li><a href="#{k}">{T(*q)}</a></li>')
    tocb = f'<div class="sec toc"><h3>{T("इस डायरी में", "In this diary")}</h3><ol>{"".join(toc)}</ol></div>'
    body = CSS + '<div class="dy">' + cover + letter + janma + tocb + ''.join(secs) + '</div>'
    html = page(_x(T(f'{nm_hi} · जीवन-डायरी', f'{nm_en} · The Life Diary')), body, 'en' if (L == 'en' or is_hl) else 'hi')
    if is_hl:
        from ..v7.authentic import hi_to_hinglish
        html = hi_to_hinglish(html)
    return html
