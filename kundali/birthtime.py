"""Free birth-time check ("Verify my birth time").

The person answers a few questions about temperament and build (signatures of the rising sign) and,
optionally, dates of past life events. Every candidate time in a window around the recorded time is
scored with the SAME chart and event code the Life Book uses (kundali.v7.report_v7: Swiss Ephemeris,
Lahiri, whole-sign houses, Vimshottari + Yogini + Jupiter/Saturn transits + KP/D60), so the lagna it
suggests is exactly the lagna the reports compute.

  trait fit   -> how well the answers match each candidate's rising sign
  event fit   -> how strongly each candidate's dashas/transits point to the dates entered
  prior       -> a gentle preference for the recorded time, wider when the person is less sure

Candidates are grouped into windows that share the same lagna and navamsha lagna (the two things a
few minutes can change), and each window gets a probability. Nothing is stored.
"""
import datetime as dt, math, random, hashlib

from .engine import varga_sign, LORD, SIGNS_HI, PL_HI
from .lex import SIGN_EN
from .v7 import report_v7 as R7

WINDOWS = (15, 30, 60, 120, 180)          # minutes either side, chosen by how sure the person is
MAX_EVENTS = 8

# ------------------------------------------------------------------ questions
def _el(e):
    """1 for the three signs of an element: fire, earth, air, water."""
    k = {'fire': 0, 'earth': 1, 'air': 2, 'water': 3}[e]
    return [1.0 if i % 4 == k else 0.0 for i in range(12)]

def _md(m):
    """1 for the four signs of a modality: movable, fixed, dual."""
    k = {'movable': 0, 'fixed': 1, 'dual': 2}[m]
    return [1.0 if i % 3 == k else 0.0 for i in range(12)]

def _sg(d):
    return [float(d.get(i, 0.0)) for i in range(12)]

# (id, english, hindi, hint_en, hint_hi, [(option id, english, hindi, weight per sign 0..1)])
QUESTIONS = [
    ('react', 'When something goes wrong, what do you usually do first?', 'कुछ ग़लत हो जाए तो आप सबसे पहले क्या करते हैं?', '', '', [
        ('fire', 'Act at once; I can get angry or fired up', 'तुरंत कदम उठाता/उठाती हूँ; ग़ुस्सा या जोश आ जाता है', _el('fire')),
        ('earth', 'Stay calm and fix it step by step', 'शांत रहकर कदम-दर-कदम सुधारता/सुधारती हूँ', _el('earth')),
        ('air', 'Talk it through and think it over', 'बात करके और सोच-विचार कर हल निकालता/निकालती हूँ', _el('air')),
        ('water', 'Feel it deeply first; I may go quiet or get emotional', 'पहले गहराई से महसूस करता/करती हूँ; चुप या भावुक हो जाता/जाती हूँ', _el('water')),
    ]),
    ('energy', 'What gives you the most energy?', 'आपको सबसे ज़्यादा ऊर्जा किससे मिलती है?', '', '', [
        ('fire', 'Challenges, competition, being first', 'चुनौती, प्रतियोगिता, सबसे आगे रहना', _el('fire')),
        ('earth', 'Security, comfort and solid results', 'सुरक्षा, आराम और ठोस नतीजे', _el('earth')),
        ('air', 'Ideas, conversation, meeting people', 'विचार, बातचीत, लोगों से मिलना', _el('air')),
        ('water', 'Close bonds, caring for others, intuition', 'गहरे रिश्ते, दूसरों की देखभाल, अंतर्ज्ञान', _el('water')),
    ]),
    ('change', 'How do you deal with change and routine?', 'बदलाव और दिनचर्या के साथ आप कैसे हैं?', '', '', [
        ('movable', 'I start changes and like new beginnings', 'मैं बदलाव शुरू करता/करती हूँ, नई शुरुआत पसंद है', _md('movable')),
        ('fixed', 'I prefer stability; once decided, I rarely change my mind', 'स्थिरता पसंद है; एक बार तय किया तो कम बदलता/बदलती हूँ', _md('fixed')),
        ('dual', 'I adapt easily and like variety; I can be restless', 'आसानी से ढल जाता/जाती हूँ, विविधता पसंद है; बेचैनी भी रहती है', _md('dual')),
    ]),
    ('goals', 'How do you work towards a goal?', 'किसी लक्ष्य की ओर आप कैसे बढ़ते हैं?', '', '', [
        ('movable', 'Fast starter, but may lose interest midway', 'तेज़ शुरुआत, पर बीच में रुचि कम हो सकती है', _md('movable')),
        ('fixed', 'Slow to start, unstoppable once committed', 'धीमी शुरुआत, पर ठान लिया तो रुकते नहीं', _md('fixed')),
        ('dual', 'I juggle several things and switch often', 'कई काम साथ करता/करती हूँ, अक्सर बदलता/बदलती हूँ', _md('dual')),
    ]),
    ('build', 'Your natural body build as a young adult?', 'युवावस्था में आपकी स्वाभाविक कद-काठी?', 'A traditional rising-sign sign', 'लग्न का पारंपरिक संकेत', [
        ('tall', 'Tall and lean, long limbs', 'लंबा और दुबला, लंबे हाथ-पैर', _sg({8: 1, 2: .9, 10: .9, 5: .6, 9: .5, 0: .3})),
        ('athletic', 'Medium height, muscular or athletic', 'मध्यम क़द, गठीला या खिलाड़ी जैसा', _sg({0: 1, 4: .9, 7: .9, 9: .4, 8: .3})),
        ('sturdy', 'Sturdy, broad-shouldered or stocky', 'मज़बूत, चौड़े कंधे या भारी-भरकम', _sg({1: 1, 4: .6, 9: .6, 7: .5, 3: .3})),
        ('soft', 'Soft, rounded, gains weight easily', 'कोमल, गोल-मटोल, वज़न जल्दी बढ़ता है', _sg({3: 1, 11: 1, 1: .6, 6: .5})),
        ('slim', 'Slim, wiry, small frame', 'पतला, फुर्तीला, छोटा ढाँचा', _sg({5: 1, 2: .7, 9: .7, 10: .4})),
    ]),
    ('impression', 'How do people usually describe you when they first meet you?', 'पहली मुलाक़ात में लोग आपको कैसा बताते हैं?', '', '', [
        ('bold', 'Bold, confident, commanding', 'निडर, आत्मविश्वासी, प्रभावशाली', _sg({0: 1, 4: 1, 8: .7, 9: .3})),
        ('grounded', 'Reliable, grounded, serious', 'भरोसेमंद, ज़मीन से जुड़े, गंभीर', _sg({1: .8, 5: .8, 9: 1, 10: .3})),
        ('charming', 'Charming, witty, sociable', 'आकर्षक, हाज़िरजवाब, मिलनसार', _sg({2: 1, 6: 1, 10: .7, 8: .3})),
        ('intense', 'Intense, private, magnetic', 'गहरे, निजी, चुंबकीय', _sg({7: 1, 9: .3, 3: .3})),
        ('gentle', 'Gentle, caring, sensitive', 'सौम्य, देखभाल करने वाले, संवेदनशील', _sg({3: 1, 11: 1, 1: .4, 6: .3})),
    ]),
    ('face', 'Which feature of your face stands out most?', 'आपके चेहरे की कौन-सी बात सबसे अलग दिखती है?', 'Skip if unsure', 'पक्का न हो तो छोड़ दें', [
        ('forehead', 'Broad forehead or strong brow, sharp gaze', 'चौड़ा माथा या उभरी भौंहें, तेज़ नज़र', _sg({0: 1, 4: .8, 8: .5})),
        ('neck', 'Strong neck, full cheeks or lips', 'मज़बूत गर्दन, भरे गाल या होंठ', _sg({1: 1, 6: .5, 3: .4})),
        ('round', 'Round face, soft eyes', 'गोल चेहरा, कोमल आँखें', _sg({3: 1, 11: .8, 1: .3})),
        ('angular', 'Thin, angular face, expressive eyes or hands', 'पतला, नुकीला चेहरा, भावपूर्ण आँखें या हाथ', _sg({2: 1, 5: .8, 9: .6, 10: .5})),
        ('piercing', 'Deep-set, piercing eyes', 'गहरी, भेदती आँखें', _sg({7: 1, 9: .4})),
    ]),
]
_Q = {q[0]: {o[0]: o[3] for o in q[5]} for q in QUESTIONS}

def questions_public():
    """The questionnaire as plain data for the page (no weights)."""
    return [dict(id=q, en=en, hi=hi, hint_en=he, hint_hi=hh, options=[dict(id=o, en=oe, hi=oh) for o, oe, oh, _ in opts])
            for q, en, hi, he, hh, opts in QUESTIONS]

def _trait(answers, sign):
    vals = [_Q[q][a][sign] for q, a in (answers or {}).items() if q in _Q and a in _Q[q]]
    return (sum(vals) / len(vals)) if vals else 0.0

def _answered(answers):
    return sum(1 for q, a in (answers or {}).items() if q in _Q and a in _Q[q])

# ------------------------------------------------------------------ words
def _sign(i): return dict(en=SIGN_EN[i], hi=SIGNS_HI[i])
def _pl(p): return dict(en=p, hi=PL_HI.get(p, p))
def _ord(n): return f"{n}{'st' if n == 1 else 'nd' if n == 2 else 'rd' if n == 3 else 'th'}"

def _evidence(cc, D, C, evs, gender):
    """Plain-words reasons for one candidate chart, event by event (same rules as the Life Book)."""
    out = []
    for e in evs:
        k = R7.KIND[e['kind']]
        sig = R7.significators(cc, e['kind'], gender)
        r = R7.score_at(cc, D, sig, e['kind'], R7.ev_date(e), C)
        md, ad, pd = r['lords']
        H = k['h'][0]
        pts = []
        pts.append(dict(ok=bool(r['vim_ok']),
                        en=f"Vimshottari {md} › {ad} › {pd}: " + ("the running lords are tied to the " if r['vim_ok'] else "the running lords are only weakly tied to the ") + f"{_ord(H)} house",
                        hi=f"विंशोत्तरी {PL_HI.get(md, md)} › {PL_HI.get(ad, ad)} › {PL_HI.get(pd, pd)}: " + (f"दशा-स्वामी {H}वें भाव से जुड़े हैं" if r['vim_ok'] else f"दशा-स्वामी {H}वें भाव से कमज़ोर रूप से जुड़े हैं")))
        jt, st = r['jt'], r['st']
        pts.append(dict(ok=bool(jt and st),
                        en=("Jupiter and Saturn both touch" if jt and st else "Only Jupiter touches" if jt else "Only Saturn touches" if st else "Neither Jupiter nor Saturn touches") + f" the {_ord(H)} house or its lord (double transit)",
                        hi=("गुरु और शनि दोनों" if jt and st else "केवल गुरु" if jt else "केवल शनि" if st else "न गुरु न शनि") + f" {H}वें भाव या उसके स्वामी को छूते हैं (दोहरा गोचर)"))
        ym, ya = r['yog']
        pts.append(dict(ok=bool(r['yog_ok']), en=f"Yogini dasha {ya}: " + ("agrees" if r['yog_ok'] else "does not add support"),
                        hi=f"योगिनी दशा {ya}: " + ("सहमत" if r['yog_ok'] else "अतिरिक्त समर्थन नहीं")))
        out.append(dict(kind=e['kind'], en=k['en'], hi=k['hi'], year=e['year'], month=e.get('month'),
                        fits=bool(r['vim_ok'] and (r['yog_ok'] or r['ts'] > 0)), points=pts))
    return out

# ------------------------------------------------------------------ chance baselines
NULL_SETS = 6       # random re-datings of the events used to measure the chance level

def _seed(base_local, inp, answers, evs):
    """Same inputs, same result: the random baselines are seeded from the inputs themselves."""
    key = f"{base_local.isoformat()}|{inp['lat']:.3f}|{inp['lon']:.3f}|{sorted(answers.items())}|" + \
          "|".join(f"{e['kind']}{e['year']}{e.get('month')}" for e in evs)
    return int(hashlib.sha256(key.encode()).hexdigest()[:12], 16)

def _random_answers(rng):
    return {q[0]: rng.choice(q[5])[0] for q in QUESTIONS}

def _random_events(rng, evs, base_local):
    """The same kinds of events at random dates in the usual age range (not after this year)."""
    out, this_year = [], dt.date.today().year
    for e in evs:
        a0, a1 = R7.KIND[e['kind']]['age']
        y0 = base_local.year + a0; y1 = min(base_local.year + a1, this_year)
        y = rng.randint(y0, y1) if y1 >= y0 else e['year']
        f = dict(e, year=y)
        if e.get('month'): f['month'] = rng.randint(1, 12)
        out.append(f)
    return out

def _z(xs):
    m = sum(xs) / len(xs); sd = math.sqrt(sum((x - m) ** 2 for x in xs) / len(xs))
    return [max(-2.5, min(2.5, (x - m) / sd)) if sd > 1e-9 else 0.0 for x in xs]

def _lag_mean(cands, vals):
    acc = {}
    for c, v in zip(cands, vals): acc.setdefault(c['lagna'], []).append(v)
    return {k: sum(v) / len(v) for k, v in acc.items()}

def _lag_margin(d):
    v = sorted(d.values(), reverse=True)
    return (v[0] - v[1]) if len(v) > 1 else 0.0

def _beat_chance(real, null):
    """Share of chance baselines the real margin beats (ties count half): 0.5 = no better than luck."""
    if not null: return 0.0
    return sum(1.0 if real > n + 1e-9 else 0.5 if abs(real - n) <= 1e-9 else 0.0 for n in null) / len(null)

# ------------------------------------------------------------------ the check
def check(inp, base_local, window, answers, events, gender):
    """inp: normalised input (kundali.report.norm_input). base_local: recorded local birth time (naive).
    window: minutes either side. answers: {question id: option id}. events: list of LifeEvent dicts."""
    window = min(WINDOWS, key=lambda w: abs(w - int(window or 60)))
    answers = {q: a for q, a in (answers or {}).items() if q in _Q and a in _Q[q]}
    evs = [e for e in (events or []) if e.get('kind') in R7.KIND and e.get('year')]
    evs = [e for e in evs if base_local.year <= e['year'] <= base_local.year + 100][:MAX_EVENTS]
    nq, ne = len(answers), len(evs)
    if nq == 0 and ne == 0:
        return dict(ok=False, reason='nothing')
    step = 1 if window <= 15 else 2 if window <= 60 else 3

    cands = []
    for off in range(-window, window + 1, step):
        loc = base_local + dt.timedelta(minutes=off)
        if ne:
            es, cc, _D, _C, _kp = R7._fit_at(inp, loc, evs, gender)
        else:
            es, cc = 0.0, R7.mkchart(inp, loc)
        cands.append(dict(off=off, lagna=cc.lagna, d9=varga_sign(cc.asc, 9), asc=cc.asc, trait=_trait(answers, cc.lagna), ev=es))

    # event fit as a z-score inside the window: only differences between candidates carry information
    if ne:
        m = sum(c['ev'] for c in cands) / len(cands)
        sd = math.sqrt(sum((c['ev'] - m) ** 2 for c in cands) / len(cands))
        for c in cands: c['evz'] = max(-2.5, min(2.5, (c['ev'] - m) / sd)) if sd > 1e-9 else 0.0
    else:
        for c in cands: c['evz'] = 0.0

    # How much better than chance is the evidence? (same idea as the Life Book's "chance rate")
    # Answers: compare the margin between the rising signs in this window with random answer sheets.
    # Events: compare the event-fit margin with the same events moved to random dates of a usual age.
    rng = random.Random(_seed(base_local, inp, answers, evs))
    lags = sorted({c['lagna'] for c in cands})
    sT = _beat_chance(_lag_margin({L: _trait(answers, L) for L in lags}),
                      [_lag_margin({L: _trait(_random_answers(rng), L) for L in lags}) for _ in range(300)]) if nq and len(lags) > 1 else 0.0
    sE = 0.0
    if ne and len(lags) > 1:
        coarse = [c for c in cands if c['off'] % 6 == 0] or cands
        real = _lag_margin(_lag_mean(coarse, _z([c['ev'] for c in coarse])))
        null = []
        for _ in range(NULL_SETS):
            fake = _random_events(rng, evs, base_local)
            sc = [R7._fit_at(inp, base_local + dt.timedelta(minutes=c['off']), fake, gender)[0] for c in coarse]
            null.append(_lag_margin(_lag_mean(coarse, _z(sc))))
        sE = _beat_chance(real, null)

    # weights grow with the amount of evidence and with how far it beats chance; the prior is wider when the
    # person is less sure. Self-description is soft evidence, so its pull is capped (at most ~5x odds between
    # two rising signs); dated events are the harder evidence.
    wT = 1.6 * min(1.0, nq / 5.0) * max(0.0, 2 * sT - 1)
    wE = ((0.35 + 0.15 * min(ne, 6)) if ne else 0.0) * max(0.0, 2 * sE - 1)
    sigma = window * 0.7
    def post(tw, ew):
        lp = [-0.5 * (c['off'] / sigma) ** 2 + tw * c['trait'] + ew * c['evz'] for c in cands]
        mx = max(lp); ps = [math.exp(x - mx) for x in lp]; z = sum(ps)
        return [p / z for p in ps]
    def lag_best(ps):
        acc = {}
        for c, p in zip(cands, ps): acc[c['lagna']] = acc.get(c['lagna'], 0.0) + p
        return max(acc, key=acc.get)
    for c, p in zip(cands, post(wT, wE)): c['p'] = p
    trait_lag = lag_best(post(wT, 0.0)) if nq else None     # what the answers alone point to
    event_lag = lag_best(post(0.0, wE)) if ne else None     # what the events alone point to

    # windows of the same lagna + navamsha lagna
    segs = []
    for c in cands:
        s = segs[-1] if segs else None
        if s and s['lagna'] == c['lagna'] and s['d9'] == c['d9']:
            s['end'] = c['off']; s['p'] += c['p']; s['members'].append(c)
        else:
            segs.append(dict(lagna=c['lagna'], d9=c['d9'], start=c['off'], end=c['off'], p=c['p'], members=[c]))
    for s in segs:
        best = max(s['members'], key=lambda c: c['p'])
        # suggest the probability-weighted centre of the window, rounded to the minute
        s['mid'] = int(round(sum(c['off'] * c['p'] for c in s['members']) / max(s['p'], 1e-12)))
        s['peak'] = best['off']
        s['trait'] = best['trait']
        s['recorded'] = s['start'] <= 0 <= s['end']
    ranked = sorted(segs, key=lambda s: -s['p'])
    best = ranked[0]
    rec = next((s for s in segs if s['recorded']), None)
    # probability of each rising sign over the whole window (the main thing the answers can confirm)
    lag = {}
    for c in cands: lag[c['lagna']] = lag.get(c['lagna'], 0.0) + c['p']
    lag_rank = sorted(lag.items(), key=lambda x: -x[1])
    best_lag, best_lag_p = lag_rank[0]
    rec_lag = rec['lagna'] if rec else None

    # evidence for the best window and for the recorded one
    def ev_for(s):
        if not ne: return []
        loc = base_local + dt.timedelta(minutes=s['mid'])
        _sc, cc, D, C, _kp = R7._fit_at(inp, loc, evs, gender)
        return _evidence(cc, D, C, evs, gender)

    # verdict on the lagna: is the recorded lagna the most likely one (or nearly)?
    rec_lag_p = lag.get(rec_lag, 0.0)
    verified = len(lag) > 1 and rec_lag is not None and (rec_lag == best_lag or rec_lag_p >= 0.8 * best_lag_p)
    # confidence in words. "High" needs dated events AND agreement between the answers and the events;
    # answers alone can at most give "medium".
    agree = (trait_lag is None or trait_lag == best_lag) and (event_lag is None or event_lag == best_lag)
    if ne >= 3 and nq >= 4 and agree and best_lag_p >= 0.75 and sE >= 0.85 and sT >= 0.75:
        conf = 'high'
    elif ((nq >= 5 and sT >= 0.75) or (ne >= 2 and sE >= 0.75)) and best_lag_p >= 0.6 and agree:
        conf = 'medium'
    else:
        conf = 'low'
    if len(lag) == 1:
        conf = 'low'
    # the exact minutes inside a lagna need dated events; say how sharp the time window is
    precision = 'sharp' if (ne >= 3 and best['p'] >= 0.45) else 'rough'

    def seg_out(s, with_ev):
        t0 = base_local + dt.timedelta(minutes=s['start'])
        t1 = base_local + dt.timedelta(minutes=s['end'] + step - 1)
        tm = base_local + dt.timedelta(minutes=s['mid'])
        d = dict(start=t0.strftime('%H:%M'), end=t1.strftime('%H:%M'), suggest=tm.strftime('%H:%M'), suggest_date=tm.strftime('%Y-%m-%d'),
                 offset=s['mid'], prob=round(s['p'], 4), lagna=_sign(s['lagna']), navamsha=_sign(s['d9']), lagna_lord=_pl(LORD[s['lagna']]),
                 trait_fit=round(s['trait'], 3), recorded=s['recorded'])
        if with_ev: d['evidence'] = ev_for(s)
        return d

    top = ranked[:3]
    out = dict(ok=True, window=window, step=step, answered=nq, events=ne, verified=verified, single_lagna=len(lag) == 1, confidence=conf, precision=precision,
               agree=dict(answers=_sign(trait_lag) if trait_lag is not None else None, events=_sign(event_lag) if event_lag is not None else None),
               beats_chance=dict(answers=round(sT, 2), events=round(sE, 2)),
               lagnas=[dict(sign=_sign(k), lord=_pl(LORD[k]), prob=round(v, 4), recorded=(k == rec_lag)) for k, v in lag_rank if v >= 0.01],
               recorded=dict(time=base_local.strftime('%H:%M'), lagna=_sign(rec['lagna']) if rec else None, navamsha=_sign(rec['d9']) if rec else None,
                             prob=round(rec['p'], 4) if rec else 0.0),
               windows=[seg_out(s, i == 0) for i, s in enumerate(top)],
               curve=[dict(off=c['off'], p=round(c['p'], 5), lagna=c['lagna']) for c in cands])
    if rec is not None and rec is not best:
        out['recorded_window'] = seg_out(rec, True)
    return out
