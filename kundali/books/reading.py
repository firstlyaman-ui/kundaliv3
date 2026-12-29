"""One reading of the chart that all three books share, so they never contradict each other.

Input: analysis.Facts for the (possibly corrected) birth time, plus the Life Book timing engine's windows.
Output: plain verdicts per life area, the current period and how hard it is, and month / year timing.
No HTML here."""
from ..log import skipped as _skipped
import datetime as dt
from ..engine import LORD, PL, NF
from . import texts as X

KENDRA, TRIKONA, DUSTHANA = (1, 4, 7, 10), (1, 5, 9), (6, 8, 12)
STRONG_DIG = ('exalted', 'moolatrikona', 'own')


# Per-area score cut-offs at the 12th, 33rd, 67th and 88th percentile of 300 random charts (seeded, 1950-2010 births),
# so "strong" means strong compared with other people, not just "has a few good points".
QUANT = {"self": [-1.2, 0.5, 2.5, 3.9], "mind": [-1.98, -0.15, 2.48, 4.44], "money": [-1.03, 1.23, 3.35, 4.64], "career": [0.58, 2.46, 4.44, 6.25],
         "education": [-1.26, 0.52, 2.77, 4.58], "marriage": [-2.3, -0.13, 2.14, 4.08], "children": [-1.8, -0.45, 2.0, 3.5], "father": [-1.4, 0.2, 2.1, 3.6],
         "mother": [-1.4, 0.2, 2.25, 3.95], "siblings": [-0.21, 1.17, 3.43, 4.79], "health": [-1.24, 0.9, 3.22, 5.21], "conflict": [0.05, 1.84, 3.7, 5.33],
         "property": [-1.1, 0.45, 2.48, 4.1], "foreign": [-0.24, 1.38, 3.21, 4.45], "friends": [-0.9, 1.0, 3.05, 4.4], "spirit": [-1.12, 0.19, 2.39, 3.9]}
HARD_CUT = (1.25, 2.3)   # 70th and ~94th percentile of the present-pressure score


def _lvl(score, key=None):
    q = QUANT.get(key, [-1.2, 0.5, 2.5, 3.9])
    return 'hard' if score < q[0] else 'weak' if score < q[1] else 'mixed' if score < q[2] else 'strong' if score < q[3] else 'very strong'


class Reading:
    def __init__(s, F, eng, gender='M', now=None):
        s.F, s.E, s.g = F, eng or {}, gender
        s.now = now or F.now
        s._areas = {}

    # ---------------------------------------------------------------- planets and periods
    def strong(s, p):
        try: return s.F.strong(p)
        except Exception:
            _skipped(); return 0.0

    def ptone(s, p):
        """How a planet's period tends to feel for this chart: ('good'|'mixed'|'hard', score)."""
        F = s.F
        h = F.h_of(p)
        if p in ('Rahu', 'Ketu'):
            disp = LORD[F.P[p]['sign']]
            sc = 0.5 * s.strong(disp)
            sc += 1.0 if h in (3, 6, 11) else 0.4 if h in (1, 4, 5, 7, 9, 10) else -1.0 if h in (8, 12) else 0
        else:
            sc = 0.6 * s.strong(p)
            sc += {'yogakaraka': 1.5, 'benefic': 0.8, 'malefic': -0.8}.get(F.fn.get(p), 0)
            sc += 0.5 if h in (1, 4, 5, 7, 9, 10) else -1.0 if h in DUSTHANA else 0.3 if h in (3, 11) else 0
            if 8 in F.owns(p) and 1 not in F.owns(p): sc -= 0.5
        if p not in ('Rahu', 'Ketu') and F.fn.get(p) == 'malefic': sc = min(sc, 0.7)   # rules hard houses for this chart
        return ('good' if sc >= 0.8 else 'hard' if sc <= -0.6 else 'mixed'), round(sc, 2)

    def link(s, md, ad):
        """How a sub-period planet stands with its main-period planet: the place it sits counted from it (1-12),
        and natural friendship of the main-period planet towards it (+1 friend, -1 enemy, 0 neutral or a node)."""
        if md == ad: return 1, 0
        F = s.F
        d = (F.P[ad]['sign'] - F.P[md]['sign']) % 12 + 1
        fr, en = NF.get(md, ((), ()))
        return d, (1 if ad in fr else -1 if ad in en else 0)

    def subtone(s, md, ad):
        """Tone of a sub-period read with its main period: the sub-period planet's own tone for this chart, raised when it
        sits in a good place from the main-period planet (1, 4, 5, 7, 9, 10, 11) and lowered in 6, 8 or 12, then nudged
        by their friendship. A planet's own sub-period inside its main period keeps its own tone."""
        t, sc = s.ptone(ad)
        if md == ad: return t, sc
        d, f = s.link(md, ad)
        sc += 0.6 if d in (1, 4, 5, 7, 9, 10, 11) else -0.8 if d in DUSTHANA else 0
        sc = round(sc + 0.3 * f, 2)
        if ad not in ('Rahu', 'Ketu') and s.F.fn.get(ad) == 'malefic': sc = min(sc, 0.7)
        return ('good' if sc >= 0.8 else 'hard' if sc <= -0.6 else 'mixed'), sc

    def areas_of(s, p):
        """Life areas a planet's period switches on: the houses it rules and the house it sits in."""
        F = s.F
        hs = list(dict.fromkeys(([F.h_of(p)] if p in F.P else []) + (F.owns(p) if p not in ('Rahu', 'Ketu') else [])))
        return [X.HOUSE_MEANS[h] for h in hs]

    def spans(s, level, start=None, end=None):
        """Vimshottari periods of a level (1 main, 2 sub) overlapping [start, end)."""
        start = start or s.now; end = end or (s.now + dt.timedelta(days=3650))
        out = [(k, v[0], v[1]) for k, v in s.F.T.items() if len(k) == level and v[1] > start and v[0] < end]
        return sorted(out, key=lambda x: x[1])

    def current(s):
        F = s.F; cur = []
        for lvl in (1, 2, 3):
            k = F.cur(lvl)
            if k: cur.append((k[-1], F.T[k][0], F.T[k][1]) + (s.ptone(k[-1]) if lvl == 1 else s.subtone(k[-2], k[-1])))
        return cur   # [(lord, start, end, tone, score)]

    # ---------------------------------------------------------------- Saturn
    def saturn(s):
        try: st = s.F.saturn_status()
        except Exception:
            _skipped(); return None
        k = st.get('kind')
        if not k: return dict(on=False, next=st.get('next'), last=st.get('last'))
        kind, phase = k
        end = st['cur'][2] if st.get('cur') else None
        return dict(on=True, kind=kind, phase=phase, end=end, start=(st['now'][0] if st.get('now') else None), next=st.get('next'))

    # ---------------------------------------------------------------- hard period
    def hard(s):
        """How hard the present is (0 light, 1 real, 2 heavy), the reasons, and when it eases."""
        F, now = s.F, s.now
        fac = []   # (weight, end, (hi, en))
        cur = s.current()
        names = {0: ('मुख्य दशा', 'main period'), 1: ('उप-दशा', 'sub-period'), 2: ('छोटी अवधि', 'short period')}
        for i, (p, a, b, tone, sc) in enumerate(cur[:2]):
            if tone == 'hard':
                w = 1.0 if i == 0 else 0.9
                fac.append((w, b, (f'{X_PL(p)[0]} की {names[i][0]} ({_d_hi(b)} तक) इस कुंडली के लिए कठिन है: {X.PERIOD_THEME[p][0]}',
                                   f'The {names[i][1]} of {p} (until {_d_en(b)}) is a difficult one for this chart: {X.PERIOD_THEME[p][1]}')))
            elif tone == 'mixed' and sc < 0:
                fac.append((0.35, b, (f'{X_PL(p)[0]} की {names[i][0]} ({_d_hi(b)} तक) मिली-जुली है, झुकाव कठिनाई की ओर।',
                                      f'The {names[i][1]} of {p} (until {_d_en(b)}) is mixed, leaning difficult.')))
        sat = s.saturn()
        if sat and sat.get('on') and sat.get('end'):
            kind, phase, end = sat['kind'], sat['phase'], sat['end']
            if kind == 'sade':
                w = 1.0 if phase == 2 else 0.7
                ph = {1: ('पहला चरण', 'first phase'), 2: ('बीच का चरण', 'middle phase'), 3: ('अंतिम चरण', 'last phase')}[phase]
                fac.append((w, end, (f'शनि की साढ़ेसाती का {ph[0]} चल रहा है (इस गोचर की अगली सीमा: {_d_hi(end)})। परंपरा इसे ज़िम्मेदारियों और दिनचर्या पर विचार का समय मानती है; बीच में विराम या चरण बदल सकता है।',
                                     f'Saturn’s seven-and-a-half-year phase (sade sati) is in its {ph[1]} (next transit boundary: {_d_en(end)}). Tradition treats it as a prompt to reflect on responsibilities and routine; a pause or change of phase can follow.')))
            elif kind == 'ashtam':
                fac.append((1.0, end, (f'शनि चंद्र राशि से आठवें घर में है ({_d_hi(end)} तक): अचानक रुकावटें, स्वास्थ्य और मन पर दबाव।',
                                       f'Saturn is passing the 8th sign from your Moon (until {_d_en(end)}): sudden obstacles and pressure on health and mind.')))
            elif kind == 'kantak':
                fac.append((0.5, end, (f'शनि चंद्र राशि से चौथे घर में है ({_d_hi(end)} तक): घर, माता और मन की शांति पर दबाव।',
                                       f'Saturn is passing the 4th sign from your Moon (until {_d_en(end)}): pressure on home, mother and peace of mind.')))
        ycur = next((y for y in s.E.get('years') or [] if y.get('now')), None)
        if ycur and (ycur.get('g') or {}).get('grade') == 'weak':
            fac.append((0.5, ycur['end'], ('इस जन्मदिन-वर्ष का कुल स्तर कमज़ोर है।', 'This birthday-year as a whole grades weak.')))
        for w in s.E.get('lean') or []:
            if w['start'] <= now < w['end']:
                fac.append((0.5, w['end'], ('अभी एक "तंगी" वाली खिड़की खुली है: खर्च, कर्ज़ और थकान पर ध्यान।', 'A lean window is open right now: watch spending, debt and fatigue.')))
                break
        score = sum(f[0] for f in fac)
        level = 0 if score < HARD_CUT[0] else 1 if score < HARD_CUT[1] else 2
        until = None
        if level:
            for f in sorted(fac, key=lambda f: f[1]):
                rest = sum(g[0] for g in fac if g[1] > f[1])
                if rest < HARD_CUT[0]: until = f[1]; break
            until = until or max(f[1] for f in fac)
        return dict(level=level, score=round(score, 2), reasons=[f[2] for f in sorted(fac, key=lambda f: -f[0])], until=until)

    # ---------------------------------------------------------------- months and years
    def months(s, n=12):
        out = []
        for y in s.E.get('years') or []:
            for m in y.get('months') or []:
                if m['end'] > s.now: out.append(m)
        return out[:n]

    def periods_ahead(s, years=10, with_main=False):
        out = [((k[-1], a, b) + s.subtone(k[0], k[-1]), k[0]) for k, a, b in s.spans(2, s.now, s.now + dt.timedelta(days=365 * years))]
        return [x + (m,) for x, m in out] if with_main else [x for x, m in out]

    def life_phases(s):
        return [(k[0], a, b) + s.ptone(k[0]) for k, a, b in s.spans(1, s.F.c.local, s.F.c.local + dt.timedelta(days=365.25 * 100))]

    # ---------------------------------------------------------------- windows from the timing engine
    def windows(s, kind, future=True, years=10):
        E = s.E
        if kind in ('income',): ws = E.get('inc') or []
        elif kind == 'lean': ws = E.get('lean') or []
        elif kind == 'health': ws = E.get('hwins') or []
        elif kind in ('father', 'mother', 'siblings'): ws = (E.get('fam') or {}).get(kind) or []
        else: ws = (E.get('allw') or {}).get(kind) or []
        lim = s.now + dt.timedelta(days=365 * years)
        if future: ws = [w for w in ws if not w.get('past') and w['start'] < lim]
        else: ws = [w for w in ws if w.get('past')]
        return sorted(ws, key=lambda w: w['start'])

    # ---------------------------------------------------------------- life areas
    def area(s, key):
        if key in s._areas: return s._areas[key]
        F, A = s.F, X.AREA[key]
        h = A['h']; kar = list(A['kar'])
        if key == 'marriage': kar = ['Venus'] if s.g != 'F' else ['Jupiter', 'Venus']
        sc = F.house_score(h)
        for o in A['oh']: sc += 0.35 * F.house_score(o)
        ks = [s.strong(k) for k in kar if k not in ('Rahu', 'Ketu')]
        if ks: sc += 0.5 * sum(ks) / len(ks)
        lines = []
        # 1. the planet that runs this area
        L = F.lord(h); Xh = F.h_of(L)
        an = X.ANAME[key]
        seen = s.__dict__.setdefault('_seen_xh', set())
        if Xh == h:
            base = X.LORD_OWN
        elif key == 'conflict' and Xh in DUSTHANA:
            base = (f'{an[0]} का स्वामी ग्रह, {X_PL(L)[0]}, कुंडली के "{X.HOUSE_MEANS[Xh][0]}" वाले हिस्से में है। विरोधियों का ग्रह जब ऐसे छिपे स्थान में बैठता है, तो विरोधी और कर्ज़ आप पर पकड़ खो देते हैं: शास्त्र इसे आपके पक्ष में गिनते हैं।',
                    f'The planet that runs {an[1]}, {L}, sits in the part of the chart for {X.HOUSE_MEANS[Xh][1]}. When the ruler of rivals sits in a hidden house like this, rivals and debts tend to lose their grip on you: a placement the classics count in your favour.')
            sc += 0.5
        elif Xh in seen:
            base = (f'{an[0]} का स्वामी ग्रह, {X_PL(L)[0]}, भी कुंडली के "{X.HOUSE_MEANS[Xh][0]}" वाले हिस्से में है, इसलिए वही असर यहाँ भी आता है।',
                    f'The planet that runs {an[1]}, {L}, also sits in the part of the chart for {X.HOUSE_MEANS[Xh][1]}, so the same pattern reaches this area too.')
        else:
            base = (f'{an[0]} का स्वामी ग्रह, {X_PL(L)[0]}, कुंडली के "{X.HOUSE_MEANS[Xh][0]}" वाले हिस्से में है। इसलिए {X.LORD_IN[Xh][0]}',
                    f'The planet that runs {an[1]}, {L}, sits in the part of the chart for {X.HOUSE_MEANS[Xh][1]}. So this part of your life {X.LORD_IN[Xh][1]}')
        dig = F.P[L]['dig']
        q = None
        if dig in STRONG_DIG: q = 'strong'; sc += 0.5
        elif dig == 'debilitated': q = 'nb' if F.nb(L) else 'weak'; sc -= (0.3 if q == 'nb' else 1)
        elif F.P[L]['combust']: q = 'combust'
        if q: base = (base[0] + ' ' + X.DIG_Q[q][0], base[1] + ' ' + X.DIG_Q[q][1])
        if Xh == h and q != 'strong': sc += 0  # own house already counted by the house score
        seen.add(Xh)
        lines.append(base)
        # 2. planets sitting in the area
        for p in F.occ(h):
            lines.append(X.PLANET_AREA.get((key, p)) or X.PLANET_IN[p])
        # 3. planets looking at the area
        for p in ('Jupiter', 'Saturn', 'Mars'):
            if p not in F.occ(h) and h in F.aspects(p):
                use = s.__dict__.setdefault('_asp_n', {}); n = use.get(p, X.AREA_N[key]); use[p] = n + 1
                lines.append(X.pick(X.ASPECT_ON[p], n))   # wording turns with each use, so it differs area to area
        # 4. the natural planet of the area
        for k in kar:
            if k in ('Rahu', 'Ketu') or k == L: continue
            v = s.strong(k)
            kn = s.__dict__.setdefault('_kar_n', {'strong': 0, 'weak': 0})
            q = 'strong' if v >= 1.5 else 'weak' if v <= -1 else None
            if q:
                w = X.pick(X.KARAKA[q], kn[q]); kn[q] += 1
                lines.append((w[0].format(p=X_PL(k)[0]), w[1].format(p=k)))
        # 5. area-specific rules
        extra, adj, cap = _special(s, key)
        lines += extra; sc += adj
        level = _lvl(sc, key)
        if cap and X.LEVELS.index(level) > X.LEVELS.index(cap): level = cap   # a real strain named above never reads as "very strong"
        # sub-periods in the next ten years that switch this area on (the planet rules or sits in its houses)
        hs = (h,) + tuple(A['oh'])
        sup = []
        for p, a, b, tone, psc in s.periods_ahead(10):
            if b <= s.now: continue
            ruled = p not in ('Rahu', 'Ketu') and any(hh in F.owns(p) for hh in hs)
            if ruled or F.h_of(p) in hs or p in kar: sup.append((p, a, b, tone))
        out = dict(key=key, title=A['t'], level=level, score=round(sc, 2), lines=lines,
                   verdict=X.pick(X.VERDICT[level], X.AREA_N[key]), advice=X.ADVICE.get(key),
                   next=s.windows(A['win']) if A['win'] else [], past=s.windows(A['win'], future=False) if A['win'] else [], periods=sup)
        if key == 'health':
            weak = sorted(range(1, 13), key=lambda hh: F.house_score(hh))[:3]
            out['body'] = [X.BODY[hh] for hh in sorted(set([6, 8] + weak))][:4]
        s._areas[key] = out
        return out

    def all_areas(s): return [s.area(a['key']) for a in X.AREAS]


def _special(s, key):
    """Extra rules that a general house score misses. Returns (lines, score adjustment, highest level allowed)."""
    F = s.F; L = []; adj = 0.0; cap = None
    if key == 'marriage':
        try: m = F.manglik()
        except Exception:
            _skipped(); m = None
        if m and m.get('present') and m.get('strength') != 'cancelled':
            if m.get('canc'):
                L.append(('मंगल की स्थिति विवाह में गर्माहट की ओर इशारा करती है ("मांगलिक"), पर कुंडली में इसका संतुलन भी है; इसलिए इसे डर की बात न मानें, केवल स्वभाव-मिलान पर ध्यान दें।',
                          'Mars sits where it heats up marriage (the "manglik" position), but the chart also balances it; so do not treat it as a fear, only match temperaments carefully.'))
            else:
                L.append(('मंगल की स्थिति विवाह में गर्माहट और टकराव की ओर इशारा करती है ("मांगलिक")। इसका अर्थ टूटना नहीं, पर गुस्से और ज़िद को संभालना पड़ेगा, और साथी का स्वभाव मिलाना ज़रूरी है।',
                          'Mars sits where it heats up marriage (the "manglik" position). It does not mean break-up, but anger and stubbornness must be managed, and matching temperament matters.'))
                adj -= 0.6
        L7 = F.lord(7)
        if F.h_of(L7) in DUSTHANA:
            cap = 'mixed'
            L.append(('विवाह का ग्रह कठिन स्थान में होने से कुंडली विवाह में देरी, दूरी या तनाव की ओर झुकती है। यह सुधरता है जब दोनों धैर्य और साफ़ बातचीत रखें।',
                      'With the marriage planet in a difficult house, the chart leans towards delay, distance or strain in marriage. It improves when both keep patience and talk openly.'))
        bad = [p for p in F.occ(7) if p in ('Saturn', 'Mars', 'Rahu', 'Ketu', 'Sun')]
        if len(bad) >= 2:
            L.append(('विवाह के स्थान में एक से अधिक कड़े ग्रह हैं, इसलिए कुंडली विवाह में टकराव या दूरी की ओर झुकती है। साथी बिना जल्दबाज़ी के चुनना, स्वभाव मिलाना और बात करके सुलझाना इसे स्थिर रखता है।',
                      'More than one demanding planet sits in the marriage area, so the chart leans towards friction or distance in marriage. Choosing a partner without hurry, matching temperaments and talking things through keep it steady.'))
            adj -= 1.5; cap = 'mixed'
        elif len(bad) == 1 and bad[0] in ('Saturn', 'Rahu', 'Mars'):
            adj -= 0.6; cap = cap or 'strong'
        if 'Saturn' in F.aspected_by(7) or 'Saturn' in F.occ(7) or F.P['Venus']['dig'] == 'debilitated':
            L.append(('कुंडली के अनुसार विवाह साथियों की तुलना में देर से होना अधिक संभावित है। देरी का अर्थ इनकार नहीं है।',
                      'By the chart, marriage later than your peers is more likely. Delay is not denial.'))
    elif key == 'money':
        dh = [y for y in F.yogas() if y[0] in ('dhana', 'lakshmi')]
        if dh:
            L.append(('कुंडली में धन जोड़ने वाले योग हैं: आय और बचत के ग्रह आपस में जुड़े हैं। लगातार मेहनत से धन टिकता है।',
                      'The chart has wealth-building combinations: the planets of income and savings are linked. With steady effort, money stays.'))
            adj += 0.7
        if F.h_of(F.lord(12)) in (2, 11) or F.h_of(F.lord(2)) == 12 or F.h_of(F.lord(11)) == 12:
            L.append(('खर्च का ग्रह धन के स्थान से जुड़ा है: पैसा आता है पर टिकता नहीं। बचत का नियम बहुत ज़रूरी है।',
                      'The planet of expense is linked to money: money comes in but does not stay. A strict saving rule is essential.'))
            adj -= 0.6
        if F.h_of(F.lord(6)) in (2, 11) or F.h_of(F.lord(2)) == 6:
            L.append(('कर्ज़ का ग्रह धन से जुड़ा है: कर्ज़ लेने की आदत बन सकती है। हर कर्ज़ के लिए चुकाने की योजना पहले बनाएँ।',
                      'The planet of debt is tied to money: borrowing can become a habit. Plan the repayment before taking any loan.'))
            adj -= 0.4
    elif key == 'career':
        ys = [y for y in F.yogas() if y[0] in ('raja', 'dharmakarma', 'yogakaraka')]
        if ys:
            L.append(('कुंडली में काम और ज़िम्मेदारी से जुड़े पारंपरिक योग हैं। उनकी दशा में अवसरों पर ध्यान दें, लेकिन सफलता आपके प्रयास और परिस्थितियों पर भी निर्भर करती है।',
                      'The chart has traditional combinations associated with work and responsibility. Their periods can be a reminder to look for opportunities, not a promise of career growth.'))
            adj += 0.6
        jvb = s.E.get('jvb') or {}
        if jvb.get('side') == 'business':
            L.append(('पारंपरिक तुलना अपने व्यवसाय या स्वतंत्र काम की ओर झुकती है। निर्णय से पहले अनुभव, खर्च और वास्तविक अवसरों की तुलना करें।',
                      'The traditional comparison leans toward business or independent work. Compare your experience, costs and real opportunities before deciding.'))
        elif jvb.get('side') in ('service', 'job'):
            L.append(('पारंपरिक तुलना नौकरी या संस्था में काम की ओर झुकती है। यह व्यापार को नहीं रोकती; कौशल, आय की ज़रूरत और जोखिम को ध्यान में रखें।',
                      'The traditional comparison leans toward employment or organisational work. It does not rule out a business; consider skills, income needs and risk.'))
    elif key == 'mind':
        mo = F.P['Moon']
        for p, (hi, en) in (('Saturn', ('चंद्र के साथ शनि: मन पर भारीपन, उदासी और ज़िम्मेदारी का बोझ। यह एक झुकाव है, भाग्य का फ़ैसला नहीं: नियमित दिनचर्या और किसी से मन की बात कहना बहुत मदद करता है।', 'Saturn with the Moon: heaviness on the mind, low mood and a burden of duty. It is a tendency, not a fixed fate: a steady routine and talking things out help a great deal.')),
                             ('Rahu', ('चंद्र के साथ राहु: बेचैनी, डर, बेवजह की चिंता और ज़्यादा सोचना।', 'Rahu with the Moon: restlessness, fears, unexplained anxiety and overthinking.')),
                             ('Ketu', ('चंद्र के साथ केतु: मन का कहीं न लगना, भीतर खालीपन, अचानक उदासी।', 'Ketu with the Moon: the mind does not settle, an inner emptiness, sudden sadness.')),
                             ('Mars', ('चंद्र के साथ मंगल: भावनाएँ तेज़, जल्दी गुस्सा।', 'Mars with the Moon: strong emotions and quick anger.'))):
            if F.conj('Moon', p):
                L.append((hi, en)); adj -= (0.9 if p in ('Saturn', 'Rahu', 'Ketu') else 0.4)
                if p in ('Saturn', 'Rahu', 'Ketu'): cap = 'mixed'
        if mo['dig'] == 'debilitated':
            L.append(('चंद्र कमज़ोर राशि में है: मन जल्दी आहत होता है और सुरक्षा का भाव कम रहता है।', 'The Moon is in its weak sign: the mind gets hurt easily and feels insecure.')); adj -= 0.8
        elif mo['dig'] in STRONG_DIG:
            L.append(('चंद्र बलवान है: मन मूल रूप से स्थिर है और जल्दी संभल जाता है।', 'The Moon is strong: the mind is basically steady and recovers quickly.')); adj += 0.6
        if F.h_of('Moon') in DUSTHANA:
            L.append(('चंद्र कठिन स्थान में है: चिंता और भावनात्मक थकान की प्रवृत्ति।', 'The Moon sits in a difficult house: a tendency to worry and emotional tiredness.')); adj -= 0.9
            cap = 'mixed' if (s.strong('Moon') < 0 or cap == 'mixed') else (cap or 'strong')
        sat = s.saturn()
        if sat and sat.get('on'):
            L.append(('अभी शनि का दबाव चंद्र पर है (ऊपर "अभी का समय" देखें); इसलिए इस समय मन का भार सामान्य से अधिक है।', 'Saturn is pressing on your Moon right now (see "this period" above), so the weight on your mind is higher than usual at present.'))
            adj -= 0.4
    elif key == 'children':
        if F.P['Jupiter']['dig'] == 'debilitated' or s.strong('Jupiter') <= -1:
            L.append(('परंपरा में गुरु को संतान और देखभाल से जोड़ते हैं। इस ग्रह-स्थिति से संतान होने की संभावना, समय या स्वास्थ्य तय नहीं होता।', 'Tradition links Jupiter with children and nurturing. This placement cannot determine fertility, timing of pregnancy or health.')); adj -= 0.4
    elif key == 'health':
        LL = F.LL
        if F.h_of(LL) in DUSTHANA:
            L.append(('आपके शरीर का ग्रह कठिन स्थान में है: यह पारंपरिक संकेत दिनचर्या पर विचार के लिए है, स्वास्थ्य-जाँच का आधार नहीं।', 'The planet of your body sits in a difficult house: tradition treats this as a prompt to reflect on routine, not a reason for medical screening.')); adj -= 0.8
        for hh in (6, 8):
            if F.h_of(F.lord(hh)) == 1:
                L.append(('षष्ठ या अष्टम भाव का स्वामी लग्न में है; यह पारंपरिक स्थान-विवरण है, रोग का संकेत नहीं।', 'A ruler of the sixth or eighth house is in the first; this is a traditional placement, not a sign of illness.')); adj -= 0.6
    elif key == 'foreign':
        if F.h_of('Rahu') in (12, 9, 7, 4) or F.h_of(F.lord(12)) in (1, 9, 10, 4):
            L.append(('परंपरा इस ग्रह-स्थिति को यात्रा या जन्म-स्थान से दूर रहने की संभावना पर विचार से जोड़ती है। वास्तविक अवसर और संसाधन देखें।', 'Tradition associates this placement with travel or living away from the birthplace. Consider real opportunities and resources.')); adj += 0.8
    elif key == 'conflict':
        if any(p in F.occ(6) for p in ('Saturn', 'Mars', 'Rahu', 'Sun')):
            L.append(('इस ग्रह-स्थिति को परंपरा प्रतिस्पर्धा और संघर्ष में प्रयास से जोड़ती है। तैयारी और निष्पक्ष समाधान पर ध्यान दें।', 'Tradition associates this placement with effort in competition and conflict. Focus on preparation and fair resolution.')); adj += 0.5
    return L, adj, cap


# small helpers used above (kept here to avoid circular imports)
from ..engine import PL_HI
MON_EN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
MON_HI = ['जनवरी', 'फ़रवरी', 'मार्च', 'अप्रैल', 'मई', 'जून', 'जुलाई', 'अगस्त', 'सितंबर', 'अक्टूबर', 'नवंबर', 'दिसंबर']
def X_PL(p): return (PL_HI.get(p, p), p)
def _d_en(d): return f'{MON_EN[d.month - 1]} {d.year}' if d else ''
def _d_hi(d): return f'{MON_HI[d.month - 1]} {d.year}' if d else ''
