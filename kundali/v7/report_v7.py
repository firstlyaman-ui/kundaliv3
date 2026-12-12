"""V7 Life Book report.
Same calculation base as the other versions: Swiss Ephemeris, Lahiri ayanamsa, whole-sign houses, mean node,
true-sidereal-year Vimshottari. On top of that:
 (a) optional birth-time rectification from past events (search +-2 hours, coarse then fine;
     KP cuspal sub-lords and D60; events weighted by the certainty the user entered);
 (b) event timing: Vimshottari to pratyantar + Jupiter/Saturn double transit + D9/D10/D7/D4;
 (c) Yogini and Jaimini Chara dasha cross-checks: a window is very strong only when all three agree;
 (d) fuller Varshphal: year lord (Varsheshvara), a few Tajik yogas, Mudda dasha, month-by-month grades;
 (e) optional life questionnaire, used to avoid predicting things that are already false;
 (f) year-by-year table from birth to age 80, past years marked "check against your life";
 (g) a written Life Book in brief or detailed prose, with certainty in words only (never scores);
 plus family, money/career, gentle health windows, favourable months, a one-page summary,
 a downloadable calendar, and a feedback loop (ticks stored against the unlock token only).
 Reader-facing text has no confidence percentages or jargon-heavy tables.
Everything except those optional ticks is rule-based and computed at request time."""
from ..log import skipped as _skipped
import datetime as dt, html as _h, math, bisect
from ..engine import (Chart, PL, SIGNS_HI, PL_HI, LORD, NAK, NAK_HI, YOGINI, yogini, varga_sign, body, asc_of, to_local)
from ..lex import SIGN_EN, MON_EN
MON_HI = ['जनवरी', 'फ़रवरी', 'मार्च', 'अप्रैल', 'मई', 'जून', 'जुलाई', 'अगस्त', 'सितंबर', 'अक्टूबर', 'नवंबर', 'दिसंबर']
YOG_HI = {y[0]: y[1] for y in YOGINI}; YOG_PL = {y[0]: y[2] for y in YOGINI}
SPAN = 120         # rectification window, minutes either side
COARSE = 10        # first pass, minutes
STEP = 2           # fine pass, minutes
FINE_RAD = 16      # fine window around the coarse best, minutes
MIN_EVENTS = 4
AGE_MAX = 80

# event kinds: houses (first is the main one), karakas, divisional chart and its house, age window for predictions
KIND = {
    'marriage':  dict(h=[7], kar=['Venus'], vn=9, vh=7, age=(18, 45), hi='विवाह / जीवनसाथी', en='Marriage / life partner', pred=True),
    'job':       dict(h=[10, 6], kar=['Saturn', 'Sun'], vn=10, vh=10, age=(17, 62), hi='नौकरी / करियर में कदम', en='Job / career step', pred=True),
    'child':     dict(h=[5], kar=['Jupiter'], vn=7, vh=5, age=(21, 45), hi='संतान', en='Children', pred=True),
    'property':  dict(h=[4], kar=['Mars', 'Venus'], vn=4, vh=4, age=(22, 75), hi='घर, ज़मीन या वाहन', en='Home, land or vehicle', pred=True),
    'move':      dict(h=[12, 9], kar=['Rahu'], vn=4, vh=4, age=(17, 75), hi='स्थान-परिवर्तन / विदेश', en='Relocation / abroad', pred=True),
    'education': dict(h=[4, 5], kar=['Mercury', 'Jupiter'], vn=24, vh=4, age=(5, 26), hi='शिक्षा में उपलब्धि', en='Education milestone', pred=True),
    'parent':    dict(h=[9, 4], kar=['Sun', 'Moon'], vn=12, vh=9, age=(0, 80), hi='माता या पिता का निधन', en='Loss of a parent', pred=False),
    'health':    dict(h=[6, 8], kar=['Saturn', 'Mars'], vn=None, vh=None, age=(0, 80), hi='बड़ी बीमारी या ऑपरेशन', en='Major illness or surgery', pred=False),
}
PRED_KINDS = [k for k, v in KIND.items() if v['pred']]
CONF = {'high': ('ऊँचा', 'High'), 'medium': ('मध्यम', 'Medium'), 'low': ('कम', 'Low')}
GRADE = {'strong': ('मज़बूत', 'Strong'), 'average': ('औसत', 'Average'), 'weak': ('कमज़ोर', 'Weak')}

def _x(s): return _h.escape(str(s), quote=False)

class Lang:
    def __init__(s, L): s.L = L
    def t(s, hi, en):
        """short label"""
        return hi if s.L == 'hi' else en if s.L == 'en' else (hi if hi == en else f'{hi} · {en}')
    def p(s, hi, en):
        """paragraph-level text"""
        return hi if s.L == 'hi' else en if s.L == 'en' else f'{hi}<span class="bien">{en}</span>'
    def pl(s, p): return s.t(PL_HI.get(p, p), p)
    def sg(s, i): return s.t(SIGNS_HI[i], SIGN_EN[i])
    def d(s, d): return s.t(f'{d.day} {MON_HI[d.month-1]} {d.year}', f'{d.day} {MON_EN[d.month-1][:3]} {d.year}')
    def ym(s, d): return s.t(f'{MON_HI[d.month-1]} {d.year}', f'{MON_EN[d.month-1][:3]} {d.year}')

# ------------------------------------------------------------------ chart helpers
def _fit_dates(e):
    if e.get('month'):
        return [dt.datetime(e['year'], e['month'], 15, 12)]
    return [dt.datetime(e['year'], m, d, 12) for m, d in ((2, 1), (4, 15), (7, 1), (9, 15), (12, 1))]

def _fit_pass(r):
    """Strict: the Vimshottari lords support the subject AND Yogini or a Jupiter/Saturn transit agrees.
    (A looser test passed 87-99% of ALL dates, so it said nothing.)"""
    return bool(r['vim_ok'] and (r['yog_ok'] or r['ts'] > 0))

def event_fit(cc, D, C, events, gender):
    """For each event the person entered: does the chart point to that period? Also the chance rate: how often a
    random date in the usual age range passes the same test, so a match can be judged against luck."""
    out, base_cache = [], {}
    for e in (events or []):
        k = e.get('kind')
        if k not in KIND or not e.get('year'): continue
        try:
            sig = significators(cc, k, gender)
            if k not in base_cache:
                a0, a1 = KIND[k]['age']; t0 = cc.local + dt.timedelta(days=365.25 * a0)
                pts = [t0 + dt.timedelta(days=91 * i) for i in range(int((a1 - a0) * 4))]
                base_cache[k] = sum(1 for t in pts if _fit_pass(score_at(cc, D, sig, k, t, C))) / max(1, len(pts))
            rs = [score_at(cc, D, sig, k, d_, C) for d_ in _fit_dates(e)]
            out.append(dict(kind=k, year=e['year'], month=e.get('month'), ok=any(_fit_pass(r) for r in rs), base=base_cache[k]))
        except Exception:
            _skipped()
            continue
    return out

def mkchart(inp, local, node='mean'):
    return Chart(inp['name_en'], (local.year, local.month, local.day, local.hour, local.minute, local.second), inp['tz'], inp['lat'], inp['lon'], inp.get('place_en', ''), node=node)
def lord_of_house(cc, h): return LORD[(cc.lagna + h - 1) % 12]
def occupants(cc, sign): return [p for p in PL if cc.sign(p) == sign]
def houses_ruled(cc, p): return [h for h in range(1, 13) if lord_of_house(cc, h) == p]

def significators(cc, kind, gender='M'):
    k = KIND[kind]; w = {}
    def add(p, v): w[p] = min(4.0, w.get(p, 0) + v)
    for i, H in enumerate(k['h']):
        f = 1.0 if i == 0 else 0.7
        add(lord_of_house(cc, H), 3 * f)
        for p in occupants(cc, (cc.lagna + H - 1) % 12): add(p, 2 * f)
    kar = list(k['kar']) + (['Jupiter'] if kind == 'marriage' and gender == 'F' else [])
    for p in kar: add(p, 1.5)
    if k['vn']:
        vl = varga_sign(cc.asc, k['vn']); vs = (vl + k['vh'] - 1) % 12
        add(LORD[vs], 2)
        for p in PL:
            if cc.varga(p, k['vn']) == vs: add(p, 1)
        add(LORD[vl], 1)
    return w

def dweight(cc, sig, p):
    v = sig.get(p, 0)
    if p in ('Rahu', 'Ketu'): v += 0.6 * sig.get(LORD[cc.sign(p)], 0)
    return min(v, 4.0)

class Dasha:
    """Vimshottari to pratyantar + Yogini, with fast lookups."""
    def __init__(s, cc, year_mode='mean'):
        vim = cc.vimshottari(levels=3, mode=year_mode, horizon=AGE_MAX + 40)
        s.lv = {1: [], 2: [], 3: []}
        for k, (a, b) in vim.items(): s.lv[len(k)].append((a, b, k))
        for L in s.lv: s.lv[L].sort(); 
        s.st = {L: [x[0] for x in s.lv[L]] for L in s.lv}
        yg = yogini(cc, levels=2, cycles=4, mode=year_mode)
        s.yv = {1: sorted((a, b, k) for k, a, b in yg if len(k) == 1), 2: sorted((a, b, k) for k, a, b in yg if len(k) == 2)}
        s.ys = {L: [x[0] for x in s.yv[L]] for L in s.yv}
    def _find(s, lst, st, t):
        i = bisect.bisect_right(st, t) - 1
        if 0 <= i < len(lst) and lst[i][0] <= t < lst[i][1]: return lst[i]
        return None
    def at(s, t):
        x = s._find(s.lv[3], s.st[3], t)
        if x: return x[2]
        x = s._find(s.lv[2], s.st[2], t)
        return (x[2] + (x[2][-1],)) if x else ('Sun', 'Sun', 'Sun')
    def yog(s, t):
        x = s._find(s.yv[2], s.ys[2], t)
        return x[2] if x else ('Mangala', 'Mangala')

_TR = {}
def transit_signs(t):
    from ..engine import SID_MODE
    key = (SID_MODE.get(), t.year, t.month, t.day)
    if len(_TR) >= 50000: _TR.clear()
    if key not in _TR:
        import swisseph as swe
        j = swe.julday(t.year, t.month, t.day, 12)
        _TR[key] = (int(body(j, 'Jupiter')[0] // 30), int(body(j, 'Saturn')[0] // 30))
    return _TR[key]

def transit_touch(cc, kind, t):
    H = KIND[kind]['h'][0]; hs = (cc.lagna + H - 1) % 12; ls = cc.sign(lord_of_house(cc, H))
    J, S = transit_signs(t)
    jt = any((x - J) % 12 in (0, 4, 6, 8) for x in (hs, ls))
    st = any((x - S) % 12 in (0, 2, 6, 9) for x in (hs, ls))
    return jt, st

def score_at(cc, D, sig, kind, t, C=None):
    md, ad, pd = D.at(t)
    ds = (0.5 * dweight(cc, sig, md) + 1.0 * dweight(cc, sig, ad) + 0.7 * dweight(cc, sig, pd)) / 4.0
    jt, st = transit_touch(cc, kind, t)
    ts = 1.0 if (jt and st) else 0.4 if (jt or st) else 0.0
    ym, ya = D.yog(t)
    yw = max(dweight(cc, sig, YOG_PL[ya]), 0.7 * dweight(cc, sig, YOG_PL[ym]))
    ys = 1.0 if yw >= 2 else 0.5 if yw >= 1 else 0.0
    vim_ok = dweight(cc, sig, ad) >= 2.5 and (dweight(cc, sig, md) + dweight(cc, sig, pd)) >= 2.5
    yog_ok = dweight(cc, sig, YOG_PL[ya]) >= 2.5
    from .extra import chara_ok
    ch_ok = bool(C is not None and chara_ok(cc, C, kind, t, KIND[kind]['h']))
    return dict(ds=ds, ts=ts, ys=ys, jt=jt, st=st, vim_ok=vim_ok, yog_ok=yog_ok, chara_ok=ch_ok,
                lords=(md, ad, pd), yog=(ym, ya),
                total=ds + ts + 0.5 * ys + (0.4 if ch_ok else 0.0))

def confidence(r):
    n = int(r['vim_ok']) + int(r['yog_ok']) + int(bool(r.get('chara_ok')))
    transit = r['jt'] and r['st']
    if n == 3 and (transit or r['ds'] >= 1.0):
        return 'high'
    if n >= 2:
        return 'medium'
    return 'low'

def strength_tag(r):
    """very_strong only when Vimshottari, Yogini and Chara all agree."""
    if r.get('vim_ok') and r.get('yog_ok') and r.get('chara_ok'):
        return 'very_strong'
    if r.get('vim_ok') and r.get('yog_ok'):
        return 'strong'
    return None

def ev_date(e):
    return dt.datetime(e['year'], e.get('month') or 7, 15 if e.get('month') else 1, 12)

# ------------------------------------------------------------------ (a) rectification
def _event_bundle(events, feedback):
    evs = [e for e in (events or []) if e.get('kind') in KIND]
    for m in (feedback or []):
        if m.get('kind') in KIND and m.get('year'):
            evs.append(dict(kind=m['kind'], year=int(m['year']), month=m.get('month'), certainty='sure', from_fb=True))
    return evs

def _fit_at(inp, loc, evs, gender):
    from .extra import Chara, ev_weight, kp_promise, d60_lagna
    from .tech import norm_calc, vim_mode
    opts = norm_calc(inp.get('v7_calc'))
    cc = mkchart(inp, loc, node=opts['node'])
    D = Dasha(cc, year_mode=vim_mode(opts))
    C = Chara(cc)
    try:
        kp = kp_promise(cc)
    except Exception:
        _skipped()
        kp = None
    tot = wsum = 0.0
    for e in evs:
        w = ev_weight(e)
        sig = significators(cc, e['kind'], gender)
        r = score_at(cc, D, sig, e['kind'], ev_date(e), C)
        kps = 0.0
        if kp and e['kind'] in kp:
            a = kp[e['kind']]['ans']
            kps = 1.0 if a == 'yes' else 0.35 if a == 'unclear' else 0.0
        d60 = 0.5 if LORD[d60_lagna(cc)] in set(KIND[e['kind']]['kar']) else 0.0
        tot += (r['total'] + 0.4 * kps + d60) * w
        wsum += w
    return tot / max(wsum, 0.01), cc, D, C, kp

def rectify(inp, base_local, events, gender, feedback=None):
    evs = _event_bundle(events, feedback)
    evs = [e for e in evs if e.get('kind') in KIND]
    out = dict(done=False, n=len(evs), offset=0, conf=None, used=base_local, table=[], reason=None)
    if len(evs) < MIN_EVENTS:
        out['reason'] = 'few' if evs else 'none'
        return out
    evs = [e for e in evs if base_local.year <= e['year'] <= base_local.year + 100]
    if len(evs) < MIN_EVENTS:
        out['reason'] = 'bad_dates'; return out
    # coarse +-2 h, then a fine 2-minute pass around the best point (and around 0)
    offsets = set(range(-SPAN, SPAN + 1, COARSE)) | {0}
    scored = {}
    def score_off(off):
        if off in scored:
            return scored[off]
        loc = base_local + dt.timedelta(minutes=off)
        sc, cc, *_rest = _fit_at(inp, loc, evs, gender)
        scored[off] = (off, sc, cc.lagna, varga_sign(cc.asc, 9), varga_sign(cc.asc, 10), varga_sign(cc.asc, 60))
        return scored[off]
    coarse = [score_off(o) for o in sorted(offsets)]
    best_c = max(coarse, key=lambda x: (round(x[1], 6), -abs(x[0])))
    lo = max(-SPAN, best_c[0] - FINE_RAD)
    hi = min(SPAN, best_c[0] + FINE_RAD)
    for o in range(lo, hi + 1, STEP):
        score_off(o)
    for o in range(max(-SPAN, -FINE_RAD), min(SPAN, FINE_RAD) + 1, STEP):
        score_off(o)
    res = list(scored.values())
    best = max(res, key=lambda x: (round(x[1], 6), -abs(x[0])))
    s0 = scored[0][1]
    gain = (best[1] - s0) / max(s0, 0.05)
    plateau = [x[0] for x in res if x[1] >= best[1] * 0.97]
    width = (max(plateau) - min(plateau)) if plateau else 0
    exact = sum(1 for e in evs if e.get('month') or (e.get('certainty') == 'sure'))
    # strict fit: a shift is accepted only with a clear gain and a narrow plateau.
    # "high" still needs six dated / sure events. A wide plateau keeps the entered time.
    if best[0] == 0 or gain < 0.15 or width > 24:
        conf = 'medium' if (best[0] == 0 and exact >= MIN_EVENTS and width <= 24) else 'low'
        off = 0
    else:
        conf = 'high' if (len(evs) >= 6 and exact >= 6 and gain >= 0.25 and width <= 16) else 'medium' if (exact >= MIN_EVENTS and gain >= 0.15) else 'low'
        off = best[0] if conf in ('high', 'medium') else 0
    table = sorted(res, key=lambda x: -x[1])[:6]
    out.update(done=True, offset=off, best=best[0], conf=conf, gain=gain, width=width, s0=s0, sbest=best[1],
               used=base_local + dt.timedelta(minutes=off), table=table, evs=evs, span=SPAN)
    return out

# ------------------------------------------------------------------ (d) SAV + Varshphal
def sav_of(cc):
    try:
        from ..compute import _jhora
        _, _, _, _, ashtakavarga = _jhora()
        h2p = [''] * 12
        def put(sg, tok): h2p[sg] = (h2p[sg] + '/' + tok) if h2p[sg] else tok
        put(cc.lagna, 'L')
        for i, p in enumerate(PL): put(cc.sign(p), str(i))
        return list(ashtakavarga.get_ashtaka_varga(h2p)[1])
    except Exception:
        _skipped()
        return None

def functional(cc, p):
    if p in ('Rahu', 'Ketu'): return 0.8 * functional(cc, LORD[cc.sign(p)])
    val = {1: 1.0, 5: 1.0, 9: 1.0, 4: 0.5, 7: 0.4, 10: 0.6, 2: 0.2, 11: 0.3, 3: -0.3, 6: -0.7, 8: -0.8, 12: -0.6}
    hs = houses_ruled(cc, p)
    return sum(val[h] for h in hs) / len(hs) if hs else 0.0

def varshphal(cc, age, mode='truesid'):
    """Tajik annual chart: the solar return at the birthplace.

    The annual chart is always cast for the exact moment the Sun returns to its natal sidereal
    longitude. The V7 year-length option (mean 365.25 / 360-day) applies to dasha arithmetic only;
    using it here moved the return by ~9 minutes per year of age (hours by middle age), which
    changed the annual lagna, Muntha house reading and year lord."""
    j = cc._jd_for_years(age, 'truesid')
    alag = int(asc_of(j, cc.lat, cc.lon)[0] // 30)
    muntha = (cc.lagna + age) % 12
    mh = (muntha - alag) % 12 + 1
    ll = LORD[alag]; llh = (int(body(j, ll)[0] // 30) - alag) % 12 + 1
    return dict(jd=j, start=to_local(j, cc.tz), alag=alag, muntha=muntha, mh=mh, lord=ll, lordh=llh, age=age)

def grade_year(cc, D, sav, vp, mid):
    md, ad, _ = D.at(mid)
    dsc = 0.6 * functional(cc, md) + 1.0 * functional(cc, ad)
    J, S = transit_signs(mid)
    if sav:
        ss = ((sav[J] - 28) + (sav[S] - 28)) / 4.0
        ss = max(-2.0, min(2.0, ss))
    else: ss = 0.0
    vs = {9: 1, 10: 1, 11: 1, 1: 0.5, 2: 0.5, 3: 0.5, 5: 0.5}.get(vp['mh'], -0.7)
    vs += 0.3 if vp['lordh'] in (1, 4, 5, 7, 9, 10) else -0.3 if vp['lordh'] in (6, 8, 12) else 0
    tot = dsc + 0.8 * ss + vs
    g = 'strong' if tot >= 1.1 else 'weak' if tot <= -0.4 else 'average'
    sgn = [x > 0.15 for x in (dsc, ss, vs)]; neg = [x < -0.15 for x in (dsc, ss, vs)]
    agree = max(sum(sgn), sum(neg))
    conf = 'high' if agree == 3 else 'medium' if agree == 2 else 'low'
    return dict(grade=g, conf=conf, md=md, ad=ad, J=J, S=S, jp=sav[J] if sav else None, sp=sav[S] if sav else None, tot=tot,
                dsc=dsc, ss=ss, vs=vs)

# ------------------------------------------------------------------ (b)+(c) event windows
def windows(cc, D, kind, gender, birth, now, life, C=None):
    sig = significators(cc, kind, gender); k = KIND[kind]
    a0, a1 = k['age']
    lo = birth + dt.timedelta(days=365.25 * a0); hi = birth + dt.timedelta(days=365.25 * min(a1, AGE_MAX))
    cand = []
    for a, b, key in D.lv[3]:
        if b < lo or a > hi: continue
        mid = a + (b - a) / 2
        r = score_at(cc, D, sig, kind, mid, C)
        if r['vim_ok'] or r['total'] >= 1.4:
            cand.append((r['total'], a, b, mid, r))
    cand.sort(key=lambda x: -x[0]); picked = []
    for c in cand:
        if all(abs((c[3] - p[3]).days) > 600 for p in picked): picked.append(c)
        if len(picked) >= 5: break
    picked.sort(key=lambda x: x[1])
    out = []
    for tot, a, b, mid, r in picked:
        tag = strength_tag(r)
        nsys = int(r['vim_ok']) + int(r['yog_ok']) + int(bool(r.get('chara_ok')))
        out.append(dict(kind=kind, start=a, end=b, mid=mid, r=r, conf=confidence(r),
                        strong=tag == 'strong', very_strong=tag == 'very_strong', tag=tag,
                        total=tot, nsys=nsys, past=b < now))
    return out, sig

# ------------------------------------------------------------------ HTML
CSS = """
*{box-sizing:border-box}html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font-family:'Noto Serif','Noto Serif Devanagari',Georgia,serif;font-size:11pt;line-height:1.55;color:#1d1d1f;background:#fff;overflow-wrap:break-word}
@page{size:A4;margin:18mm 14mm 16mm 14mm}
.v7cover{text-align:center;padding:16mm 6mm 10mm;break-after:page;border:1.4pt solid #5E1224;border-radius:4mm;margin:0 0 8mm;background:linear-gradient(180deg,#fffaf2,#fff)}
.v7cover .t1{font:700 22pt 'Noto Serif','Noto Serif Devanagari',serif;color:#5E1224;margin:0 0 2mm}
.v7cover .t2{font:600 12pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#444;margin:0 0 8mm}
.v7cover .nm{font:700 19pt 'Noto Serif','Noto Serif Devanagari',serif;margin:0 0 2mm}
.v7cover .bd{font:10.5pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#333;margin:0 0 6mm}
.v7cover .chw{width:min(78mm,80%);margin:0 auto 6mm}.v7cover .chw svg{width:100%;height:auto}
.v7cover .br{font:700 11pt 'Noto Sans',sans-serif;color:#5E1224;margin-top:6mm}.v7cover .sm{font:9.5pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#555;margin-top:2mm}
h2.h{font:700 15pt 'Noto Serif','Noto Serif Devanagari',serif;color:#5E1224;border-bottom:1.2pt solid #5E1224;padding-bottom:1.5mm;margin:9mm 0 3mm;break-after:avoid}
h2.h .n{margin-right:3mm}
h3.s{font:700 12pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#2b2b2b;margin:5mm 0 2mm;break-after:avoid}
p{margin:0 0 2.2mm}.bien{display:block;color:#444;font-size:.95em;margin-top:.8mm}
table.t7{width:100%;border-collapse:collapse;font:9.6pt 'Noto Sans','Noto Sans Devanagari',sans-serif;margin:2mm 0 4mm;table-layout:auto}
table.t7 th{background:#f3ece4;color:#3a2a20;text-align:left;font-weight:700;padding:1.2mm 1.5mm;border:.5pt solid #cdbfae}
table.t7 td{padding:1.1mm 1.5mm;border:.5pt solid #ddd;vertical-align:top}table.t7 tr{break-inside:avoid}
.kv7{display:grid;grid-template-columns:auto 1fr;gap:1.2mm 4mm;font:10pt 'Noto Sans','Noto Sans Devanagari',sans-serif;margin:2mm 0 4mm}.kv7 b{color:#5E1224}
.note{border-left:3pt solid #B8902F;background:#FFFBF0;padding:2mm 3.5mm;margin:2.5mm 0;font-size:10pt}
.warn{border-left:3pt solid #A35A00;background:#fff4e8;padding:2mm 3.5mm;margin:2.5mm 0;font-size:10pt}
.card{border:.6pt solid #E3D3B0;border-radius:2mm;padding:2mm 3mm;margin:2mm 0;background:#FFFDF8;break-inside:avoid}
.card h4{margin:0 0 1mm;font:700 11pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#5E1224}
.win{display:grid;grid-template-columns:minmax(0,1fr);gap:.6mm;padding:1.4mm 0;border-top:.5pt dotted #d8c9ad;font:9.8pt 'Noto Sans','Noto Sans Devanagari',sans-serif}
.win:first-of-type{border-top:0}.win .when{font-weight:700}.win .why{color:#5b4a42;font-size:9.2pt}
.pill{display:inline-block;padding:.2mm 2.2mm;border-radius:99px;font:700 8.6pt 'Noto Sans','Noto Sans Devanagari',sans-serif;margin-left:1.5mm;white-space:nowrap}
.c-high,.g-strong{background:#e3f1ea;color:#1f5e47}.c-medium,.g-average{background:#f4ecd8;color:#6b4e12}.c-low,.g-weak{background:#f6e3e0;color:#7a2b22}
.past{background:#eef0f4;color:#3c4558}.now{background:#5E1224;color:#fff}.strong7{background:#1f5e47;color:#fff}
.yt{font:9.4pt 'Noto Sans','Noto Sans Devanagari',sans-serif;margin:2mm 0 4mm}
.yr{display:grid;grid-template-columns:16mm 1fr;gap:0 3mm;padding:1.6mm 0;border-top:.5pt solid #eadfcd;break-inside:avoid}
.yr .y{font-weight:700;color:#5E1224;line-height:1.25}.yr .y small{display:block;font-weight:400;color:#666}
.yr .d{min-width:0}.yr .m{color:#5b4a42;font-size:8.9pt}.yr .ev{margin-top:.6mm}
.yr.ispast{background:linear-gradient(90deg,#f6f7fa,transparent)}.yr.isnow{background:#fff6e6}
.disc{font:9.4pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#3a2a20;border:.8pt solid #B8902F;border-radius:2mm;padding:2.5mm 4mm;margin-top:5mm;line-height:1.5}
.small{font-size:9pt;color:#555}
ul.pts{margin:1mm 0 3mm 5mm;padding:0}ul.pts li{margin:0 0 1.2mm}

.sum{border:1pt solid #E3D3B0;border-radius:3mm;padding:3mm 3.5mm;margin:2mm 0 4mm;background:#FFFDF8;break-inside:avoid}
.sum ol{margin:1mm 0 2mm 5mm;padding:0}.sum li{margin:0 0 1.4mm}
.mb{display:flex;flex-wrap:wrap;gap:2px;margin-top:1.2mm}
.mb i{flex:0 0 16px;width:16px;height:16px;border-radius:2px;font:700 7.2pt/16px 'Noto Sans',sans-serif;text-align:center;font-style:normal;color:#3a2a20}
.mb i.g-strong{background:#cfe8dc}.mb i.g-average{background:#f0e4c4}.mb i.g-weak{background:#f3d5d0}
.pill.very7{background:#124a38;color:#fff}
.ans-yes{color:#1f5e47;font-weight:700}.ans-no{color:#7a2b22;font-weight:700}.ans-unclear{color:#6b4e12;font-weight:700}
.fb{border:.8pt dashed #B8902F;border-radius:2mm;padding:2.5mm 3.5mm;margin:3mm 0;background:#fffaf0}
.fb label{display:block;margin:1mm 0;font:10pt 'Noto Sans','Noto Sans Devanagari',sans-serif}
.icsbtn{display:inline-block;margin:2mm 2mm 0 0;padding:1.5mm 3.5mm;border-radius:99px;background:#5E1224;color:#fff;font:700 9.5pt 'Noto Sans','Noto Sans Devanagari',sans-serif;text-decoration:none}
#v7data{display:none}
@media screen and (max-width:640px){.mb i{flex-basis:20px;width:20px;height:20px;line-height:20px;font-size:9px}.sum{padding:3mm}}
@media screen and (max-width:640px){body{font-size:15px}.v7cover{padding:10mm 4mm 8mm}.v7cover .t1{font-size:24px}.v7cover .nm{font-size:21px}
 h2.h{font-size:19px}h3.s{font-size:16px}table.t7{font-size:12.5px}.kv7{font-size:13.5px;grid-template-columns:minmax(0,auto) minmax(0,1fr)}
 .yt,.win{font-size:13px}.yr{grid-template-columns:52px minmax(0,1fr)}.pill{font-size:11px}
 .tw{overflow-x:auto;max-width:100%}}
@media print{.yr,.card{break-inside:avoid}}
"""

def build_html_v7(inp, L='en', now=None, computed=None, pages=None):
    from .tech import calc_context, norm_calc
    from ..translit import name_hi as _nh
    if not inp.get('place_hi') and inp.get('place_en'): inp = dict(inp, place_hi=_nh(inp['place_en']))   # "Lucknow" -> "लखनऊ" even if only the English name was given
    if not inp.get('name_hi') and inp.get('name_en'): inp = dict(inp, name_hi=_nh(inp['name_en']))
    opts = norm_calc(inp.get('v7_calc'))
    with calc_context(opts):
        return _build_html_v7_inner(inp, L, now, computed, pages, opts)

def engine(inp, L, now, computed, opts):
    """All timing and chart data for the books (no prose). Shared by the Life Book, the Life Diary and the Complete Kundali."""
    from .tech import infer_life, vim_mode, norm_calc as _norm
    now = now or dt.datetime.now()
    lg = Lang('hi' if L == 'hl' else L); T, P = lg.t, lg.p
    gender = inp.get('gender', 'M')
    events = inp.get('events') or []
    life = infer_life(inp.get('life') or {}, events)
    base = dt.datetime(inp['Y'], inp['M'], inp['D'], inp['h'], inp['mi'], inp.get('s', 0))
    feedback = inp.get('feedback') or []
    failed = inp.get('failed') or []
    ymode = vim_mode(opts)
    rect = rectify(inp, base, events, gender, feedback)
    used = rect['used']
    use_pre = computed and rect['offset'] == 0 and opts == _norm(getattr(computed[0], 'options', None)) and getattr(computed[0], 'node', 'mean') == opts['node']
    cc = computed[0] if use_pre else mkchart(inp, used, node=opts['node'])
    from .extra import (Chara, year_lord, tajik_yogas, mudda_year, month_grades, theme_windows,
                        FAMILY, job_vs_business, health_windows, muhurta_months, remedies, kp_promise,
                        to_ics, KP_Q)
    D = Dasha(cc, year_mode=ymode); C = Chara(cc); sav = sav_of(cc)
    try:
        kp = kp_promise(cc)
    except Exception:
        _skipped()
        kp = None
    birth = cc.local
    nm_en = inp['name_en']; nm_hi = inp.get('name_hi') or nm_en
    place = inp.get('place_short_en') or inp.get('place_en', ''); place_hi = inp.get('place_short_hi') or (inp.get('place_hi') or place).split(',')[0].strip()
    cur = D.at(now); ycur = D.yog(now)
    def S(key, num, th, te, body): return f'<div class="sec" id="{key}"><h2 class="h" id="{key}_h"><span class="n">{num}</span><span>{T(th, te)}</span></h2>{body}</div>'
    def pill(cls, txt): return f'<span class="pill {cls}">{txt}</span>'
    def cpill(c): return pill('c-' + c, T('भरोसा: ', 'Confidence: ') + T(*CONF[c]))
    def tm(d): return f'{d.hour:02d}:{d.minute:02d}'

    # ---- life questionnaire facts
    married = life.get('marital') == 'married'
    kids = life.get('children'); job = life.get('job'); health = life.get('health'); sibs = life.get('siblings')

    # ---- (b)(c) windows
    allw = {}
    for kd in PRED_KINDS:
        if kd == 'job' and job == 'retired':
            w, _ = windows(cc, D, kd, gender, birth, now, life, C); w = [x for x in w if x['past']]
        else:
            w, _ = windows(cc, D, kd, gender, birth, now, life, C)
        allw[kd] = w
    def label_for(wd):
        kd = wd['kind']; base_hi, base_en = KIND[kd]['hi'], KIND[kd]['en']
        note = None
        if kd == 'marriage' and married and not wd['past']: note = ('आप विवाहित हैं: इसे रिश्ते के लिए अच्छे समय के रूप में पढ़ें, नए विवाह के रूप में नहीं।', 'You are married: read this as a good period for the relationship, not as a new marriage.')
        if kd == 'marriage' and life.get('marital') == 'single' and wd['past']: note = ('आपने विवाह नहीं बताया: इसे रिश्तों पर ध्यान वाले समय के रूप में पढ़ें।', 'You reported no marriage: read this as a relationship-focused period.')
        if kd == 'child' and kids and not wd['past']: note = ('आपकी संतान है: यह केवल तब लागू है जब आप और संतान की योजना बना रहे हों।', 'You already have children: this applies only if you plan another child.')
        if kd == 'child' and kids == 0 and wd['past']: note = ('आपने संतान नहीं बताई: पिछली खिड़की को परिवार-संबंधी समय के रूप में पढ़ें।', 'You reported no children: read this past window as a family-focused period.')
        if kd == 'job' and job == 'student' and not wd['past']: note = ('आप विद्यार्थी हैं: इसे पहली नौकरी या इंटर्नशिप के समय के रूप में पढ़ें।', 'You are a student: read this as a window for a first job or internship.')
        if kd == 'job' and job in ('homemaker', 'not_working') and not wd['past']: note = ('इसे काम या आय के अवसर के रूप में पढ़ें।', 'Read this as a work or income opportunity.')
        return base_hi, base_en, note
    for kd in list(allw):
        if kd == 'marriage' and life.get('marital') in ('married', 'divorced', 'widowed'):
            pass   # kept, relabelled by label_for
    reported = {}
    for e in events:
        reported.setdefault(e['year'], []).append(e)
    from .tech import merge_windows, apply_failed_flag
    for kd in list(allw):
        allw[kd] = apply_failed_flag(merge_windows(allw[kd]), failed)

    # ---- (d)(f) year table
    years = []
    for age in range(0, AGE_MAX + 1):
        vp = varshphal(cc, age, ymode)
        start = vp['start']; end = to_local(cc._jd_for_years(age + 1, 'truesid'), cc.tz)
        mid = start + (end - start) / 2
        g = grade_year(cc, D, sav, vp, mid)
        yl = year_lord(cc, age, vp)
        vp['ylord'] = yl
        mud = mudda_year(cc, vp)
        yogas = tajik_yogas(cc, vp, yl)
        months = month_grades(cc, D, C, sav, vp, yl, mud, now)
        evs = [w for kd in allw for w in allw[kd] if start <= w['mid'] < end]
        years.append(dict(age=age, start=start, end=end, mid=mid, vp=vp, g=g, evs=evs,
                          ylord=yl, mudda=mud, yogas=yogas, months=months,
                          past=end < now, now=start <= now < end, rep=[e for e in events if e['year'] == start.year or e['year'] == end.year and (e.get('month') or 7) < end.month]))
    ythis = next((y for y in years if y['now']), None)
    # other theme windows
    fam = {}
    for fk, spec in FAMILY.items():
        fam[fk], _ = theme_windows(cc, D, C, spec['h'], spec['kar'], spec['vn'], spec['vh'], birth, now, age=(0, 80), n=4, gap=600)
    inc, _ = theme_windows(cc, D, C, [2, 11], ['Jupiter', 'Venus'], 10, 11, birth, now, age=(18, 75), n=5, gap=500)
    lean, _ = theme_windows(cc, D, C, [6, 8, 12], ['Saturn', 'Rahu'], 10, 6, birth, now, age=(18, 75), n=4, gap=700)
    jvb = job_vs_business(cc, life)
    hwins, area_l, area_6 = health_windows(cc, D, C, birth, now)
    muh = muhurta_months(cc, D, C, now, horizon=18)
    ylord_now = ythis['ylord'] if ythis else LORD[cc.lagna]
    rems = remedies(cc, D, now, ylord_now)

    # ---------------- Life Book (reader-facing prose; engine stays above)
    try:
        from ..heads import chart_items_std
        from ..render_pdf import north_chart_std
        b_, it_ = chart_items_std(cc, 1, 'Asc')
        if L in ('en', 'hl'):
            _en_map = [('ल', 'Asc'), ('सू', 'Su'), ('चं', 'Mo'), ('मं', 'Ma'), ('बु', 'Me'),
                       ('गु', 'Ju'), ('शु', 'Ve'), ('श', 'Sa'), ('रा', 'Ra'), ('के', 'Ke'),
                       ('(व)', '(R)'), ('(अ)', '(C)')]
            def _tr_lab(s):
                for k, v in _en_map:
                    s = s.replace(k, v)
                return s
            it_ = {h: [(_tr_lab(lab), col, dg) for (lab, col, dg) in lst] for h, lst in it_.items()}
        chart_svg = north_chart_std(b_, it_, 300, 300, fs=16, numfs=12)
    except Exception:
        _skipped()
        chart_svg = ''
    from .lifebook import render as render_book
    try: fit = event_fit(cc, D, C, events, gender)
    except Exception:
        _skipped(); fit = None
    from . import tech as _tech
    age_now = max(0, int((now - birth).days / 365.25))
    try:
        ylord_full, pvb_scores, ylord_method = _tech.varsheshwara(cc, age_now, ythis['vp']) if ythis else (None, {}, '')
    except Exception:
        _skipped()
        ylord_full, pvb_scores, ylord_method = (ythis['ylord'] if ythis else None), {}, ''
    if ythis and ylord_full:
        ythis = dict(ythis)
        ythis['ylord'] = ylord_full
        ythis['pvb'] = pvb_scores
        ythis['ylord_method'] = ylord_method
        ylord_now = ylord_full
    def _varga_read(cc_, lg_, sure_, g_):
        try:
            from ..varga_read import varga_readings
            from .tech import html_table
            return varga_readings(cc_, lg_.t, sure_, g_, html_table, lg_.p)
        except Exception:
            _skipped()
            return ''
    tech = dict(
        calc=opts,
        planets=_tech.planet_rows(cc),
        houses=_tech.house_rows(cc),
        yogas=_tech.yogas_present(cc, language=('hi' if L in ('hi', 'hl') else 'en')),
        dasha=_tech.dasha_table(D, birth, now),
        ads=_tech.next_ads(cc, D, now, n=4),
        transits=_tech.saturn_and_jupiter_timeline(cc, birth, now),
        saturn_now=_tech.current_saturn_flags(cc, now),
        sav_months=_tech.sav_month_rows(cc, sav, now, months=18),
        career=_tech.career_fields(cc),
        mangal=_tech.mangal_dosha(cc),
        spouse=_tech.spouse_children(cc, life, gender),
        match=_tech.match_pair(cc, inp.get('partner'), gender),
        sixth=_tech.sixth_care_note(cc),
        karakas=_tech.chara_karakas(cc),
        kaal=cc.kaal_sarp(),
        failed=failed,
        pvb=pvb_scores,
        ylord_method=ylord_method,
        shadbala=_tech.shadbala_summary(computed),
        avasthas=_tech.avastha_rows(cc),
        pratyantar=_tech.pratyantar_12m(D, now, months=14),
        sky_today=_tech.todays_sky(cc, now),
        sade_sati=_tech.sade_sati_table(cc, birth, now),
        shodashvarga=_tech.shodashvarga_rows(cc),
        varga_read=_varga_read(cc, lg, bool(inp.get('time_sure')), gender),
        kp_subs=_tech.kp_sublord_rows(cc),
        jaimini=_tech.jaimini_summary(cc),
        chara_dasha=_tech.chara_dasha_rows(cc, C, birth, now),
        tara=_tech.nakshatra_tara_info(cc),
    )
    return dict(locals())


def _build_html_v7_inner(inp, L, now, computed, pages, opts):
    E = engine(inp, L, now, computed, opts)
    (lg, T, P, gender, events, life, base, feedback, failed, rect, used, cc, D, C, sav, kp, birth, nm_en, nm_hi, place, place_hi,
     allw, years, ythis, fam, inc, lean, jvb, hwins, area_l, area_6, muh, rems, chart_svg, tech, fit, now) = (
        E[k] for k in ('lg', 'T', 'P', 'gender', 'events', 'life', 'base', 'feedback', 'failed', 'rect', 'used', 'cc', 'D', 'C', 'sav', 'kp', 'birth', 'nm_en', 'nm_hi', 'place', 'place_hi',
                       'allw', 'years', 'ythis', 'fam', 'inc', 'lean', 'jvb', 'hwins', 'area_l', 'area_6', 'muh', 'rems', 'chart_svg', 'tech', 'fit', 'now'))
    from .lifebook import render as render_book
    from .extra import to_ics
    html = render_book(
        lg, inp, L, now, cc, D, C, sav, kp, rect, base, used, birth,
        events, life, feedback, allw, years, ythis, fam, inc, lean, jvb,
        hwins, area_l, area_6, muh, rems, chart_svg, nm_en, nm_hi, place, place_hi,
        MIN_EVENTS=MIN_EVENTS, tech=tech, fit=fit,
    )
    class _R: pass
    R = _R(); R.rect = rect; R.years = years; R.windows = allw; R.used = used; R.sav = sav
    top5 = []
    for kd in PRED_KINDS:
        fut = [w for w in allw.get(kd, []) if not w.get('past')]
        if fut:
            top5.append(fut[0])
    top5 = sorted(top5, key=lambda w: w['start'])[:5]
    R.kp = kp; R.family = fam; R.muhurta = muh; R.top = top5; R.ics = to_ics(
        [dict(w, label_en=KIND[w['kind']]['en']) for kd in PRED_KINDS for w in allw[kd]], muh, nm_en, now)
    return html, R
