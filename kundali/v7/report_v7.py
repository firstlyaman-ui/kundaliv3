"""V7 Life timeline report.
Same calculation base as the other versions: Swiss Ephemeris, Lahiri ayanamsa, whole-sign houses, mean node,
true-sidereal-year Vimshottari. On top of that:
 (a) optional birth-time rectification from past events (search +-2 hours, coarse then fine;
     KP cuspal sub-lords and D60; events weighted by the certainty the user entered);
 (b) event timing: Vimshottari to pratyantar + Jupiter/Saturn double transit + D9/D10/D7/D4;
 (c) Yogini and Jaimini Chara dasha cross-checks: a window is very strong only when all three agree;
 (d) fuller Varshphal: year lord (Varsheshvara), a few Tajik yogas, Mudda dasha, month-by-month grades;
 (e) optional life questionnaire, used to avoid predicting things that are already false;
 (f) year-by-year table from birth to age 80, past years marked "check against your life";
 (g) high / medium / low confidence on every prediction; no death or disease predictions;
 plus family, money/career, gentle health windows, muhurta months, a one-page summary,
 a downloadable calendar, and a feedback loop (ticks stored against the unlock token only).
Everything except those optional ticks is rule-based and computed at request time."""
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
def mkchart(inp, local):
    return Chart(inp['name_en'], (local.year, local.month, local.day, local.hour, local.minute, local.second), inp['tz'], inp['lat'], inp['lon'], inp.get('place_en', ''))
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
    def __init__(s, cc):
        vim = cc.vimshottari(levels=3, horizon=AGE_MAX + 40)
        s.lv = {1: [], 2: [], 3: []}
        for k, (a, b) in vim.items(): s.lv[len(k)].append((a, b, k))
        for L in s.lv: s.lv[L].sort(); 
        s.st = {L: [x[0] for x in s.lv[L]] for L in s.lv}
        yg = yogini(cc, levels=2, cycles=4)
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
    key = (t.year, t.month, t.day // 10)
    if key not in _TR:
        import swisseph as swe
        j = swe.julday(t.year, t.month, t.day, 12)
        _TR[key] = (int(body(j, 'Jupiter')[0] // 30), int(body(j, 'Saturn')[0] // 30))
        if len(_TR) > 50000: _TR.clear()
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
    cc = mkchart(inp, loc)
    D = Dasha(cc)
    C = Chara(cc)
    try:
        kp = kp_promise(cc)
    except Exception:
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
    # conservative: a shift is accepted only with a clear gain; "high" needs six dated / sure events
    if best[0] == 0 or gain < 0.10:
        conf = 'medium' if (best[0] == 0 and exact >= MIN_EVENTS) else 'low'
        off = 0
    else:
        conf = 'high' if (len(evs) >= 6 and exact >= 6 and gain >= 0.25 and width <= 20) else 'medium' if (exact >= MIN_EVENTS) else 'low'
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
        return None

def functional(cc, p):
    if p in ('Rahu', 'Ketu'): return 0.8 * functional(cc, LORD[cc.sign(p)])
    val = {1: 1.0, 5: 1.0, 9: 1.0, 4: 0.5, 7: 0.4, 10: 0.6, 2: 0.2, 11: 0.3, 3: -0.3, 6: -0.7, 8: -0.8, 12: -0.6}
    hs = houses_ruled(cc, p)
    return sum(val[h] for h in hs) / len(hs) if hs else 0.0

def varshphal(cc, age):
    """Tajik annual chart: the moment the Sun returns to its birth (sidereal) longitude, at the birthplace."""
    j = cc._jd_for_years(age, 'truesid')
    alag = int(asc_of(j, cc.lat, cc.lon)[0] // 30)
    muntha = (cc.lagna + age) % 12
    mh = (muntha - alag) % 12 + 1
    ll = LORD[alag]; llh = (int(body(j, ll)[0] // 30) - alag) % 12 + 1
    return dict(jd=j, start=to_local(j, cc.tz), alag=alag, muntha=muntha, mh=mh, lord=ll, lordh=llh)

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
        out.append(dict(kind=kind, start=a, end=b, mid=mid, r=r, conf=confidence(r),
                        strong=tag == 'strong', very_strong=tag == 'very_strong', tag=tag, past=b < now))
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
    now = now or dt.datetime.now()
    lg = Lang(L); T, P = lg.t, lg.p
    gender = inp.get('gender', 'M')
    events = inp.get('events') or []
    life = inp.get('life') or {}
    base = dt.datetime(inp['Y'], inp['M'], inp['D'], inp['h'], inp['mi'], inp.get('s', 0))
    feedback = inp.get('feedback') or []
    rect = rectify(inp, base, events, gender, feedback)
    used = rect['used']
    cc = computed[0] if (computed and rect['offset'] == 0) else mkchart(inp, used)
    from .extra import (Chara, year_lord, tajik_yogas, mudda_year, month_grades, theme_windows,
                        FAMILY, job_vs_business, health_windows, muhurta_months, remedies, kp_promise,
                        to_ics, MONEY_KIND, KP_Q)
    D = Dasha(cc); C = Chara(cc); sav = sav_of(cc)
    try:
        kp = kp_promise(cc)
    except Exception:
        kp = None
    birth = cc.local
    nm_en = inp['name_en']; nm_hi = inp.get('name_hi') or nm_en
    place = inp.get('place_short_en') or inp.get('place_en', ''); place_hi = inp.get('place_short_hi') or place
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

    # ---- (d)(f) year table
    years = []
    for age in range(0, AGE_MAX + 1):
        vp = varshphal(cc, age)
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

    # ---------------- cover
    try:
        from ..heads_v3 import chart_items_v3
        from ..render_v3 import north_chart_v3
        b_, it_ = chart_items_v3(cc, 1, 'Asc'); chart_svg = north_chart_v3(b_, it_, 300, 300, fs=16, numfs=12)
    except Exception:
        chart_svg = ''
    rect_line = (T(f'जन्म-समय सुधारा गया: {tm(base)} → {tm(used)} ({T(*CONF[rect["conf"]])} भरोसा)', f'Birth time corrected: {tm(base)} → {tm(used)} ({CONF[rect["conf"]][1].lower()} confidence)')
                 if rect['done'] and rect['offset'] else T('जन्म-समय: जैसा दिया गया', 'Birth time: as entered') if not rect['done'] else T('जन्म-समय जाँचा गया: दिया गया समय ही रखा गया', 'Birth time checked: the entered time was kept'))
    cover = (f'<div class="v7cover"><div class="t1">{T("जीवन-समयरेखा रिपोर्ट", "Life Timeline Report")}</div>'
             f'<div class="t2">{T("V7 · जन्म से 80 वर्ष तक, साल-दर-साल", "V7 · Year by year, from birth to age 80")}</div>'
             f'<div class="nm">{_x(T(nm_hi, nm_en) if L != "en" else nm_en)}</div>'
             f'<div class="bd">{lg.d(base)} · {tm(base)} (UTC{inp["tz"]:+.2f}) · {_x(T(place_hi, place))}</div>'
             f'<div class="chw">{chart_svg}</div><div class="sm">{rect_line}</div>'
             f'<div class="br">Shubham Kedia</div><div class="sm">{T("निजी रिपोर्ट · तैयार", "Private report · prepared")} {lg.d(now)}</div></div>')

    # ---------------- at a glance
    gl = [(T('लग्न', 'Ascendant'), lg.sg(cc.lagna)), (T('चंद्र राशि', 'Moon sign'), lg.sg(cc.sign('Moon'))),
          (T('जन्म नक्षत्र', 'Birth star'), T(NAK_HI[int(cc.pos['Moon'] // (40 / 3))], NAK[int(cc.pos['Moon'] // (40 / 3))])),
          (T('अभी विंशोत्तरी दशा', 'Vimshottari now'), ' – '.join(lg.pl(p) for p in cur)),
          (T('अभी योगिनी दशा', 'Yogini now'), ' – '.join(T(YOG_HI[y], y) for y in ycur)),
          (T('अभी चर दशा', 'Chara now'), ' – '.join(lg.sg(x) for x in C.at(now))),
          (T('जन्म-समय', 'Birth time'), rect_line)]
    if ythis: gl.append((T('इस साल का ग्रेड', 'This year'), pill('g-' + ythis['g']['grade'], T(*GRADE[ythis['g']['grade']])) + ' ' + cpill(ythis['g']['conf']) + ' · ' + T('वर्षेश्वर ', 'Year lord ') + lg.pl(ythis['ylord'])))
    glance = (f'<div class="sec" id="glance"><h2 class="h" id="glance_h"><span class="n"></span><span>{T("एक नज़र में", "At a glance")}</span></h2>'
              '<div class="kv7">' + ''.join(f'<b>{a}</b><span>{b}</span>' for a, b in gl) + '</div>'
              + f'<p class="note">{P("हर भविष्यवाणी पर भरोसे का स्तर (ऊँचा / मध्यम / कम) लिखा है। बीते सालों पर “अपने जीवन से मिलाएँ” लिखा है: वहाँ आप ख़ुद जाँच सकते हैं कि रिपोर्ट कितनी सही बैठती है।", "Every prediction carries a confidence level (high / medium / low). Past years are marked “check against your life”, so you can see for yourself how well the report fits.")}</p></div>')

    # ---------------- 1 birth details + rectification
    b1 = '<div class="kv7">' + ''.join(f'<b>{a}</b><span>{b}</span>' for a, b in [
        (T('दिया गया जन्म-समय', 'Birth time entered'), f'{lg.d(base)} · {tm(base)}'),
        (T('रिपोर्ट में प्रयुक्त समय', 'Time used in this report'), f'{lg.d(used)} · {tm(used)}'),
        (T('स्थान', 'Place'), f'{_x(T(place_hi, place))} · {inp["lat"]:.4f}, {inp["lon"]:.4f}'),
        (T('गणना', 'Calculation'), T('स्विस एफ़ेमेरिस, लाहिरी अयनांश, पूर्ण-राशि भाव', 'Swiss Ephemeris, Lahiri ayanamsa, whole-sign houses'))]) + '</div>'
    b1 += f'<h3 class="s">{T("जन्म-समय सुधार (रेक्टिफ़िकेशन)", "Birth-time rectification")}</h3>'
    if not rect['done']:
        why = {'none': ('आपने जीवन की कोई पिछली घटना नहीं दी, इसलिए जन्म-समय सुधार नहीं किया गया। रिपोर्ट दिए गए समय पर बनी है।', 'You did not enter any past life events, so birth-time rectification was not done. The report uses the time you entered.'),
               'few': (f'आपने {rect["n"]} घटना दी; सुधार के लिए कम से कम {MIN_EVENTS} चाहिए। इसलिए जन्म-समय सुधार नहीं किया गया। रिपोर्ट दिए गए समय पर बनी है।', f'You entered {rect["n"]} event(s); rectification needs at least {MIN_EVENTS}. So birth-time rectification was not done. The report uses the time you entered.'),
               'bad_dates': ('घटनाओं के साल जन्म के बाद के होने चाहिए; सुधार नहीं किया गया।', 'Event years must fall after the birth; rectification was not done.')}[rect['reason']]
        b1 += f'<p class="warn">{P(*why)}</p>'
        b1 += f'<p>{P("जन्म-समय में कुछ मिनट का अंतर भी नवांश (D9), दशमांश (D10) और दशा की तारीख़ों को बदल सकता है। अगली बार 4 से 6 पक्की घटनाएँ (विवाह, पहली नौकरी, संतान, घर, स्थान-परिवर्तन) देकर समय की जाँच करवा सकते हैं।", "Even a few minutes of birth-time error can change the D9, D10 and the dasha dates. You can enter 4 to 6 firm past events (marriage, first job, child, home, move) to have the time checked.")}</p>'
    else:
        if rect['offset']:
            b1 += f'<p class="note">{P(f"आपकी {rect["n"]} घटनाओं से ±2 घंटे में पहले मोटे चरण में, फिर हर {STEP} मिनट पर जाँच की गई। सबसे अच्छा मेल {tm(used)} पर मिला ({rect["offset"]:+d} मिनट)। यह रिपोर्ट इसी सुधरे समय पर बनी है।", f"Your {rect["n"]} events were first scanned across ±2 hours, then checked every {STEP} minutes near the best fit. The best fit is {tm(used)} ({rect["offset"]:+d} min). This report uses the corrected time.")} {cpill(rect["conf"])}</p>'
        elif rect.get('best', 0) and rect['conf'] == 'low':
            b1 += f'<p class="warn">{P(f"सबसे अच्छा मेल {rect["best"]:+d} मिनट पर मिला, पर अंतर बहुत छोटा या अस्थिर है, इसलिए दिया गया समय ही रखा गया।", f"The best fit was at {rect["best"]:+d} min, but the margin is small or unstable, so the entered time was kept.")} {cpill("low")}</p>'
        else:
            b1 += f'<p class="note">{P(f"आपकी {rect["n"]} घटनाओं से ±{SPAN} मिनट में जाँच की गई। दिया गया समय उतना ही अच्छा या बेहतर बैठता है, इसलिए वही रखा गया।", f"Your {rect["n"]} events were tested within ±{SPAN} minutes. The entered time fits as well as or better than any nearby time, so it was kept.")} {cpill(rect["conf"])}</p>'
        rows = ''.join(f'<tr><td>{o:+d} {T("मि.", "min")}</td><td>{tm(base + dt.timedelta(minutes=o))}</td><td>{sc:.2f}</td><td>{lg.sg(l1)}</td><td>{lg.sg(n9)}</td><td>{lg.sg(n10)}</td><td>{lg.sg(n60)}</td></tr>' for o, sc, l1, n9, n10, n60 in rect['table'])
        b1 += (f'<div class="tw"><table class="t7"><tr><th>{T("अंतर", "Shift")}</th><th>{T("समय", "Time")}</th><th>{T("मेल अंक", "Fit score")}</th><th>{T("लग्न", "Asc")}</th><th>D9</th><th>D10</th><th>D60</th></tr>{rows}</table></div>'
               f'<p class="small">{P("मेल अंक = हर घटना की तारीख़ पर विंशोत्तरी, योगिनी और चर दशा, गुरु-शनि का दोहरा गोचर, KP भाव-उपस्वामी, D60, और आपकी दी हुई पक्का/लगभग-पक्का वज़न। यह एक नियम-आधारित अनुमान है, प्रमाण नहीं। खोज ±2 घंटे तक सीमित है।", "Fit score = how well Vimshottari, Yogini and Chara, the Jupiter–Saturn double transit, the KP cuspal sub-lord and D60 at each event date match that event, weighted by the certainty you entered. It is a rule-based estimate, not proof. The search is limited to ±2 hours.")}</p>')
        evrows = ''.join(f'<li>{T(KIND[e["kind"]]["hi"], KIND[e["kind"]]["en"])}: {(lg.ym(ev_date(e)) if e.get("month") else e["year"])}</li>' for e in rect['evs'])
        b1 += f'<h3 class="s">{T("आपकी दी हुई घटनाएँ", "Events you entered")}</h3><ul class="pts">{evrows}</ul>'
    s1 = S('janma', 1, 'जन्म विवरण और जन्म-समय की जाँच', 'Birth details and birth-time check', b1)

    # ---------------- 2 how to read + questionnaire
    q = []
    if life:
        JOB = {'salaried': ('नौकरी', 'salaried job'), 'business': ('व्यापार', 'business'), 'student': ('विद्यार्थी', 'student'), 'homemaker': ('गृहिणी / गृहस्थ', 'homemaker'), 'not_working': ('अभी काम नहीं', 'not working now'), 'retired': ('सेवानिवृत्त', 'retired')}
        MAR = {'single': ('अविवाहित', 'single'), 'married': ('विवाहित', 'married'), 'divorced': ('तलाक़शुदा', 'divorced'), 'widowed': ('विधवा / विधुर', 'widowed')}
        HL = {'none': ('कोई बड़ी समस्या नहीं', 'no major issue'), 'ongoing': ('चल रही स्वास्थ्य समस्या', 'an ongoing condition'), 'past_major': ('पहले बड़ी बीमारी/ऑपरेशन', 'a past major illness or surgery')}
        if job: q.append(T('काम: ', 'Work: ') + T(*JOB[job]) + ' — ' + T('नौकरी की खिड़कियाँ इसी हिसाब से लिखी गईं।', 'career windows are worded to match.'))
        if life.get('marital'): q.append(T('वैवाहिक स्थिति: ', 'Marital status: ') + T(*MAR[life['marital']]) + ' — ' + T('विवाह की खिड़कियाँ इसी हिसाब से लिखी गईं।', 'marriage windows are worded to match.'))
        if kids is not None: q.append(T(f'संतान: {kids}', f'Children: {kids}') + ' — ' + T('संतान की खिड़कियाँ इसी हिसाब से लिखी गईं।', 'child windows are worded to match.'))
        if sibs is not None: q.append(T(f'भाई-बहन: {sibs}', f'Siblings: {sibs}') + ' — ' + T('भाई-बहन की संख्या पर कोई भविष्यवाणी नहीं की गई।', 'no prediction is made about the number of siblings.'))
        if health: q.append(T('स्वास्थ्य: ', 'Health: ') + T(*HL[health]) + ' — ' + T('यह रिपोर्ट किसी बीमारी की भविष्यवाणी नहीं करती।', 'this report makes no disease predictions.'))
    b2 = (f'<ul class="pts"><li>{P("<b>भरोसा ऊँचा</b>: विंशोत्तरी, योगिनी और चर दशा तीनों एक साथ इशारा करते हैं, और गोचर भी साथ देता है।", "<b>High confidence</b>: Vimshottari, Yogini and Chara all point the same way, and the transit agrees or the dasha score is strong.")}</li>'
          f'<li>{P("<b>मध्यम</b>: तीन में से दो इशारे मिलते हैं। <b>कम</b>: केवल एक इशारा।", "<b>Medium</b>: two of the three agree. <b>Low</b>: only one points there.")}</li>'
          f'<li>{P("<b>बहुत मज़बूत</b> केवल तब लिखा है जब विंशोत्तरी, योगिनी और चर — तीनों दशाएँ — एक ही विषय की ओर इशारा करें। “मज़बूत (दो दशाएँ)” तब है जब विंशोत्तरी और योगिनी सहमत हों, चर नहीं।", "<b>Very strong</b> is shown only when Vimshottari, Yogini and Chara — all three dashas — point to the same theme. “Strong (two dashas)” means Vimshottari and Yogini agree but Chara does not.")}</li>'
          f'<li>{P("साल का ग्रेड (मज़बूत / औसत / कमज़ोर) दशा-स्वामियों, उस साल गुरु-शनि जिस राशि में हैं उसके सर्वाष्टक अंकों, और वर्षफल (मुंथा) से बना है।", "The year grade (strong / average / weak) combines the dasha lords, the Sarvashtakavarga points of the signs Jupiter and Saturn occupy that year, and the Varshphal (Muntha).")}</li>'
          f'<li>{P("मृत्यु, गंभीर बीमारी या पक्की घटनाओं की कोई भविष्यवाणी नहीं की जाती। हर बात संभावना है, गारंटी नहीं।", "No prediction of death, serious illness or certain events is made. Every statement is a tendency, not a guarantee.")}</li></ul>')
    b2 += f'<h3 class="s">{T("आपकी जीवन-जानकारी", "Your life answers")}</h3>'
    b2 += (f'<ul class="pts">' + ''.join(f'<li>{x}</li>' for x in q) + '</ul>') if q else f'<p>{P("आपने छोटी प्रश्नावली नहीं भरी। इसलिए कुछ खिड़कियाँ (जैसे विवाह या संतान) ऐसी बातें बता सकती हैं जो आपके जीवन में पहले हो चुकी हैं; उन्हें उसी हिसाब से पढ़ें।", "You did not fill in the short questionnaire, so some windows (such as marriage or children) may describe things that have already happened in your life; read them accordingly.")}</p>'
    if health in ('ongoing', 'past_major'): b2 += f'<p class="note">{P("स्वास्थ्य के बारे में अपने डॉक्टर की सलाह ही मानें। यह रिपोर्ट स्वास्थ्य पर कोई भविष्यवाणी नहीं करती।", "For health, follow your doctor’s advice. This report makes no health predictions.")}</p>'
    s2 = S('howto', 2, 'यह रिपोर्ट कैसे पढ़ें', 'How to read this report', b2)

    # ---------------- 3 Vimshottari (MD/AD) + current pratyantars
    md_rows = ''
    for a, b, k in D.lv[1]:
        if a > birth + dt.timedelta(days=365.25 * (AGE_MAX + 1)): break
        if b < birth: continue
        isnow = a <= now < b
        md_rows += f'<tr{" class=now" if isnow else ""}><td><b>{lg.pl(k[0])}</b>{(" " + pill("now", T("अभी", "now"))) if isnow else ""}</td><td>{lg.d(max(a, birth))}</td><td>{lg.d(b)}</td><td>{int(max(0, (a - birth).days) / 365.25)}–{int((b - birth).days / 365.25)}</td></tr>'
    b3 = f'<p>{P("विंशोत्तरी दशा जन्म के चंद्र-नक्षत्र से चलती है। नीचे महादशाएँ और अभी चल रही अंतर्दशा के प्रत्यंतर हैं।", "The Vimshottari dasha runs from the birth Moon’s star. Below are the main periods and the sub-sub periods (pratyantar) of the current sub-period.")}</p>'
    b3 += f'<div class="tw"><table class="t7"><tr><th>{T("महादशा", "Main period")}</th><th>{T("से", "From")}</th><th>{T("तक", "To")}</th><th>{T("आयु", "Age")}</th></tr>{md_rows}</table></div>'
    adl = [x for x in D.lv[2] if x[2][0] == cur[0]]
    b3 += f'<h3 class="s">{T("वर्तमान महादशा की अंतर्दशाएँ", "Sub-periods of the current main period")}: {lg.pl(cur[0])}</h3>'
    b3 += '<div class="tw"><table class="t7"><tr><th>' + T('अंतर्दशा', 'Sub-period') + '</th><th>' + T('से', 'From') + '</th><th>' + T('तक', 'To') + '</th></tr>' + ''.join(
        f'<tr{" class=now" if a <= now < b else ""}><td>{lg.pl(k[1])}</td><td>{lg.d(a)}</td><td>{lg.d(b)}</td></tr>' for a, b, k in adl) + '</table></div>'
    pdl = [x for x in D.lv[3] if x[2][:2] == cur[:2]]
    b3 += f'<h3 class="s">{T("प्रत्यंतर दशाएँ", "Pratyantar (sub-sub periods)")}: {lg.pl(cur[0])} – {lg.pl(cur[1])}</h3>'
    b3 += '<div class="tw"><table class="t7"><tr><th>' + T('प्रत्यंतर', 'Pratyantar') + '</th><th>' + T('से', 'From') + '</th><th>' + T('तक', 'To') + '</th></tr>' + ''.join(
        f'<tr><td>{lg.pl(k[2])}{(" " + pill("now", T("अभी", "now"))) if a <= now < b else ""}</td><td>{lg.d(a)}</td><td>{lg.d(b)}</td></tr>' for a, b, k in pdl) + '</table></div>'
    s3 = S('dasha', 5, 'विंशोत्तरी दशा (प्रत्यंतर तक)', 'Vimshottari dasha (to pratyantar level)', b3)

    # ---------------- 4 Yogini cross-check
    yrows = ''
    for a, b, k in D.yv[1]:
        if b < birth: continue
        if a > birth + dt.timedelta(days=365.25 * (AGE_MAX + 1)): break
        yrows += f'<tr{" class=now" if a <= now < b else ""}><td>{T(YOG_HI[k[0]], k[0])} ({lg.pl(YOG_PL[k[0]])})</td><td>{lg.d(max(a, birth))}</td><td>{lg.d(b)}</td></tr>'
    b4 = f'<p>{P("योगिनी दशा (36 साल का चक्र, 8 योगिनियाँ) दूसरी स्वतंत्र समय-पद्धति है। चर दशा (जैमिनी, के.एन. राव क्रम) तीसरी है: यह राशि-आधारित है, ग्रह-आधारित नहीं। “बहुत मज़बूत” केवल तब लिखा है जब तीनों पद्धतियाँ एक ही विषय की ओर इशारा करें।", "The Yogini dasha (a 36-year cycle of 8 yoginis) is a second, independent timing system. Chara dasha (Jaimini, K.N. Rao progression) is the third: it is sign-based, not planet-based. “Very strong” is used only when all three systems point to the same theme.")}</p>'
    b4 += f'<div class="tw"><table class="t7"><tr><th>{T("योगिनी (स्वामी)", "Yogini (lord)")}</th><th>{T("से", "From")}</th><th>{T("तक", "To")}</th></tr>{yrows}</table></div>'
    crows = ''
    for a, b, sg in C.maha:
        if b < birth: continue
        if a > birth + dt.timedelta(days=365.25 * (AGE_MAX + 1)): break
        crows += f'<tr{" class=now" if a <= now < b else ""}><td>{lg.sg(sg)}</td><td>{lg.d(max(a, birth))}</td><td>{lg.d(b)}</td></tr>'
    b4 += f'<h3 class="s">{T("चर दशा (के.एन. राव क्रम)", "Chara dasha (K.N. Rao progression)")}</h3>'
    b4 += f'<div class="tw"><table class="t7"><tr><th>{T("राशि", "Sign")}</th><th>{T("से", "From")}</th><th>{T("तक", "To")}</th></tr>{crows}</table></div>'
    s4 = S('yogini', 6, 'योगिनी और चर दशा से मिलान', 'Yogini and Chara dasha cross-check', b4)

    # ---------------- 5 divisional charts used
    vr = ''
    for n, nm_h, nm_e, kd in ((9, 'नवांश (D9)', 'Navamsha (D9)', 'marriage'), (10, 'दशमांश (D10)', 'Dashamsha (D10)', 'job'), (7, 'सप्तांश (D7)', 'Saptamsha (D7)', 'child'), (4, 'चतुर्थांश (D4)', 'Chaturthamsha (D4)', 'property')):
        vl = varga_sign(cc.asc, n); vh = KIND[kd]['vh']; vs = (vl + vh - 1) % 12
        occ = [p for p in PL if cc.varga(p, n) == vs]
        vr += (f'<tr><td><b>{T(nm_h, nm_e)}</b></td><td>{T(KIND[kd]["hi"], KIND[kd]["en"])}</td><td>{lg.sg(vl)}</td>'
               f'<td>{vh} · {lg.sg(vs)} · {T("स्वामी", "lord")} {lg.pl(LORD[vs])}</td><td>{", ".join(lg.pl(p) for p in occ) or "—"}</td></tr>')
    b5 = f'<p>{P("हर विषय के लिए उसकी वर्ग-कुंडली का संबंधित भाव, उसका स्वामी और उसमें बैठे ग्रह, जन्म-कुंडली के भाव-स्वामी और कारक ग्रह के साथ, “विषय के ग्रह” माने गए हैं।", "For each theme, the relevant house of its divisional chart, that house’s lord and the planets in it are counted as the theme’s planets, together with the birth-chart house lord and the natural significator.")}</p>'
    b5 += f'<div class="tw"><table class="t7"><tr><th>{T("वर्ग", "Chart")}</th><th>{T("विषय", "Theme")}</th><th>{T("लग्न", "Asc")}</th><th>{T("भाव · राशि · स्वामी", "House · sign · lord")}</th><th>{T("ग्रह", "Planets")}</th></tr>{vr}</table></div>'
    if not inp.get('time_sure') and not (rect['done'] and rect['conf'] in ('high', 'medium')):
        b5 += f'<p class="warn">{P("जन्म-समय पक्का नहीं बताया गया और सुधार भी नहीं हुआ, इसलिए D10, D7 और D4 पर आधारित बातों का भरोसा अपने आप कम माना जाना चाहिए।", "The birth time was not marked as confirmed and was not rectified, so anything resting on the D10, D7 and D4 should be treated as less reliable.")}</p>'
    s5 = S('vargas', 7, 'प्रयुक्त वर्ग-कुंडलियाँ: D9, D10, D7, D4', 'Divisional charts used: D9, D10, D7, D4', b5)

    # ---------------- 6 event timing
    b6 = f'<p>{P("हर विषय के लिए वे प्रत्यंतर-दशाएँ चुनी गईं जिनमें दशा-स्वामी उस विषय के ग्रह हैं; फिर उस समय गुरु और शनि का गोचर (दोहरा गोचर) और योगिनी दशा जाँची गई। तारीख़ें प्रत्यंतर की शुरुआत और अंत हैं।", "For each theme, the pratyantar periods whose lords are that theme’s planets were selected; then the Jupiter and Saturn transit at that time (double transit) and the Yogini dasha were checked. Dates are the start and end of the pratyantar.")}</p>'
    for kd in PRED_KINDS:
        w = allw[kd]
        b6 += f'<div class="card"><h4>{T(KIND[kd]["hi"], KIND[kd]["en"])}</h4>'
        if not w:
            b6 += f'<p class="small">{P("इस आयु-सीमा में कोई साफ़ खिड़की नहीं मिली।", "No clear window was found in this age range.")}</p>'
        for wd in w:
            r = wd['r']; hi_, en_, note = label_for(wd)
            when = f'{lg.ym(wd["start"])} – {lg.ym(wd["end"])}'
            age = int((wd['mid'] - birth).days / 365.25)
            tags = cpill(wd['conf']) + (pill('very7', T('बहुत मज़बूत (तीनों दशाएँ)', 'Very strong (all three dashas)')) if wd.get('very_strong') else pill('strong7', T('मज़बूत (दो दशाएँ)', 'Strong (two dashas)')) if wd.get('strong') else '') + (pill('past', T('बीता हुआ: अपने जीवन से मिलाएँ', 'Past: check against your life')) if wd['past'] else '')
            why = (T('दशा', 'Dasha') + ': ' + ' – '.join(lg.pl(p) for p in r['lords']) + ' · ' + T('योगिनी', 'Yogini') + ': ' + T(YOG_HI[r['yog'][1]], r['yog'][1]) +
                   ' · ' + T('गुरु', 'Jupiter') + (' ✓' if r['jt'] else ' –') + ' ' + T('शनि', 'Saturn') + (' ✓' if r['st'] else ' –'))
            b6 += f'<div class="win"><div class="when">{when} · {T("आयु", "age")} {age} {tags}</div><div class="why">{why}</div>' + (f'<div class="small">{P(*note)}</div>' if note else '') + '</div>'
        b6 += '</div>'
    b6 += f'<p class="small">{P("माता-पिता के निधन या बीमारी जैसी बातें केवल जन्म-समय जाँचने के लिए (आपकी दी हुई पिछली घटनाओं के रूप में) इस्तेमाल होती हैं; इनकी भविष्यवाणी नहीं की जाती।", "Events such as a parent’s death or an illness are used only to check the birth time (as past events you entered); they are never predicted.")}</p>'
    s6 = S('events', 8, 'घटनाओं का समय', 'Event timing', b6)

    # ---------------- 7 year by year
    yt = ''
    for y in years:
        g = y['g']; vp = y['vp']
        st = ' ispast' if y['past'] else ' isnow' if y['now'] else ''
        lab = pill('past', T('अपने जीवन से मिलाएँ', 'check against your life')) if y['past'] else (pill('now', T('यह साल', 'this year')) if y['now'] else '')
        evs = ''
        for wd in y['evs']:
            hi_, en_, _n = label_for(wd)
            evs += f'<div class="ev">• {T(hi_, en_)} {cpill(wd["conf"])}{pill("very7", T("तीनों दशाएँ", "all three")) if wd.get("very_strong") else pill("strong7", T("दो दशाएँ", "two dashas")) if wd.get("strong") else ""}</div>'
        for e in y['rep']:
            evs += f'<div class="ev small">◦ {T("आपने बताया", "You reported")}: {T(KIND[e["kind"]]["hi"], KIND[e["kind"]]["en"])}</div>'
        sav_t = (f' · SAV {g["jp"]}/{g["sp"]}' if g['jp'] is not None else '')
        mud_now = next((p for a,b,p in y['mudda'] if a <= (now if y['now'] else y['mid']) < b), y['mudda'][0][2])
        mb = ''.join(f'<i class="g-{m["grade"]}" title="{MON_EN[m["i"]]}">{ (MON_EN[m["i"]][:1] if L=="en" else str(m["i"]+1)) }</i>' for m in y['months'])
        yog_t = ''
        if y['yogas']:
            yg = y['yogas'][0]
            yog_t = ' · ' + T('इथसाल' if yg['yoga']=='ithasala' else 'ईसर्फ', yg['yoga'].title()) + f' {lg.pl(yg["a"])}/{lg.pl(yg["b"])}'
        yt += (f'<div class="yr{st}"><div class="y">{y["start"].year}<small>{T("आयु", "age")} {y["age"]}</small></div><div class="d">'
               f'<div>{pill("g-" + g["grade"], T(*GRADE[g["grade"]]))}{cpill(g["conf"])} {lab}</div>'
               f'<div class="m">{T("वर्षेश्वर", "Year lord")} {lg.pl(y["ylord"])} · {T("मुद्दा", "Mudda")} {lg.pl(mud_now)} · {lg.pl(g["md"])}–{lg.pl(g["ad"])} · {T("गुरु", "Ju")} {(g["J"] - cc.lagna) % 12 + 1} · {T("शनि", "Sa")} {(g["S"] - cc.lagna) % 12 + 1}{sav_t} · {T("मुंथा", "Muntha")} {vp["mh"]}{yog_t}</div>'
               f'<div class="mb" aria-label="{T("महीनों का ग्रेड", "month grades")}">{mb}</div>{evs}</div></div>')
    b7 = (f'<p>{P("हर पंक्ति एक जन्मदिन से अगले जन्मदिन (सूर्य की वापसी) तक का साल है। वर्षेश्वर पाँच अधिकारियों में से वार्षिक कुंडली की गरिमा और दृष्टि से चुना गया है (पूरी पंचवर्गीय-बल पद्धति नहीं)। मुद्दा उसी साल की संक्षिप्त विंशोत्तरी है। रंगीन वर्ग बारह सौर महीने हैं (मज़बूत / औसत / कमज़ोर), मुद्दा स्वामी और गुरु-शनि गोचर से। यह पूरा मास-प्रवेश नहीं है।", "Each row is one year from a birthday to the next (Sun return). The year lord (Varsheshvara) is chosen from the five officers by dignity and aspect in the annual chart (not the full Panchavargeeya-bala method). Mudda is that year’s compressed Vimshottari. The coloured squares are twelve solar months (strong / average / weak) from the Mudda lord and Jupiter–Saturn transits; they are not a full Maasa-pravesh chart.")}</p>'
          f'<div class="yt">{yt}</div>')
    s7 = S('years', 13, 'साल-दर-साल: जन्म से 80 वर्ष तक', 'Year by year: birth to age 80', b7)

    # ---------------- 8 SAV + Varshphal
    if sav:
        srow = ''.join(f'<tr><td>{lg.sg(i)}</td><td>{(i - cc.lagna) % 12 + 1}</td><td><b>{sav[i]}</b></td></tr>' for i in range(12))
        b8 = f'<p>{P("सर्वाष्टकवर्ग हर राशि को 0 से 56 के बीच अंक देता है (कुल 337)। जिस राशि में गुरु या शनि गोचर करें, उसके अंक 28 से ऊपर हों तो वह साल आसान माना जाता है।", "Sarvashtakavarga gives each sign 0 to 56 points (337 in all). When Jupiter or Saturn transits a sign with more than 28 points, that year is considered easier.")}</p>'
        b8 += f'<div class="tw"><table class="t7"><tr><th>{T("राशि", "Sign")}</th><th>{T("भाव", "House")}</th><th>SAV</th></tr>{srow}</table></div><p class="small">{T("कुल", "Total")}: {sum(sav)}</p>'
    else:
        b8 = f'<p class="warn">{P("सर्वाष्टकवर्ग इस बार नहीं बन पाया; साल का ग्रेड केवल दशा और वर्षफल से बना है।", "Sarvashtakavarga could not be computed this time; the year grade uses only the dasha and the Varshphal.")}</p>'
    vrows = ''
    for y in years:
        if not (y['now'] or (y['start'] > now and y['age'] <= (ythis['age'] + 2 if ythis else 2))): continue
        vp = y['vp']
        vrows += f'<tr><td>{lg.d(vp["start"])}</td><td>{lg.sg(vp["alag"])}</td><td>{lg.sg(vp["muntha"])} · {vp["mh"]}</td><td>{lg.pl(y["ylord"])}</td><td>{lg.pl(vp["lord"])} · {vp["lordh"]}</td><td>{T(*GRADE[y["g"]["grade"]])}</td></tr>'
    b8 += f'<h3 class="s">{T("वर्षफल (ताजिक वार्षिक कुंडली)", "Varshphal (Tajik annual chart)")}</h3>'
    b8 += f'<p>{P("वर्षफल कुंडली उस क्षण की है जब सूर्य जन्म के समय वाली (निरयण) जगह पर लौटता है, जन्म-स्थान के लिए। यहाँ वार्षिक लग्न, मुंथा, वार्षिक लग्नेश, वर्षेश्वर (पाँच अधिकारियों में से गरिमा और दृष्टि से, बिना पूरी पंचवर्गीय-बल के) और मुद्दा दशा ली गई है। कुछ ताजिक योग (इथसाल / ईसर्फ) भी दिखते हैं।", "The Varshphal chart is cast for the moment the Sun returns to its birth (sidereal) position, at the birthplace. It uses the annual ascendant, the Muntha, the annual lagna lord, a Varsheshvara chosen from the five officers by dignity and aspect (without full Panchavargeeya-bala), and the Mudda dasha. A few Tajik yogas (Ithasala / Esarpha) are also shown.")}</p>'
    if vrows: b8 += f'<div class="tw"><table class="t7"><tr><th>{T("वर्ष-प्रवेश", "Year starts")}</th><th>{T("वार्षिक लग्न", "Annual Asc")}</th><th>{T("मुंथा · भाव", "Muntha · house")}</th><th>{T("वर्षेश्वर", "Year lord")}</th><th>{T("लग्नेश · भाव", "Asc lord · house")}</th><th>{T("ग्रेड", "Grade")}</th></tr>{vrows}</table></div>'
    s8 = S('sav', 14, 'सर्वाष्टकवर्ग और वर्षफल', 'Sarvashtakavarga and Varshphal', b8)


    def render_wins(wins, title_hi, title_en, intro_hi, intro_en):
        body = f'<p>{P(intro_hi, intro_en)}</p>'
        if not wins:
            return body + f'<p class="small">{P("इस विषय पर स्पष्ट खिड़की नहीं मिली।", "No clear window was found for this theme.")}</p>'
        body += f'<h3 class="s">{T(title_hi, title_en)}</h3>'
        for wd in wins:
            age = int((wd['mid'] - birth).days / 365.25)
            tags = cpill(wd['conf'])
            if wd.get('tag') == 'very_strong':
                tags += pill('very7', T('बहुत मज़बूत (तीनों दशाएँ)', 'Very strong (all three dashas)'))
            elif wd.get('tag') == 'strong':
                tags += pill('strong7', T('मज़बूत (दो दशाएँ)', 'Strong (two dashas)'))
            if wd['past']:
                tags += pill('past', T('बीता हुआ: अपने जीवन से मिलाएँ', 'Past: check against your life'))
            when = f"{lg.ym(wd['start'])} – {lg.ym(wd['end'])}"
            md, ad, pd = wd['r']['lords']
            why = T('दशा', 'Dasha') + f': {lg.pl(md)} – {lg.pl(ad)} – {lg.pl(pd)}'
            body += f'<div class="win"><div class="when">{when} · {T("आयु", "age")} {age} {tags}</div><div class="why">{why}</div></div>'
        return body

    # ---------------- 3 one-page summary
    flat = [dict(wd, label_hi=KIND[wd['kind']]['hi'], label_en=KIND[wd['kind']]['en']) for kd in PRED_KINDS for wd in allw[kd]]
    future = [w for w in flat if not w['past']]
    future.sort(key=lambda w: ({'high':0,'medium':1,'low':2}[w['conf']], w['start']))
    top5 = (future or sorted(flat, key=lambda w: w['start']))[:5]
    REM_HI = {'timing': 'अगली अनुकूल खिड़की में ही बड़ा कदम उठाएँ, जल्दबाज़ी में नहीं।',
              'charity': 'वैकल्पिक दान: उस ग्रह से जुड़ी साधारण सेवा (भूखे को भोजन, या ज़रूरतमंद की मदद) — यह चिकित्सा नहीं है।',
              'remember': 'वैकल्पिक स्मरण: वर्षेश्वर या लग्नेश का नाम जप / एक छोटा रोज़ का अनुष्ठान, यदि आप चाहें।'}
    REM_EN = {'timing': 'Take a large step in the next favourable window, not in a hurry.',
              'charity': 'Optional charity linked to that planet (a meal, or help for someone in need) — this is not medical advice.',
              'remember': 'Optional remembrance: a short daily recitation of the year lord or lagna lord, if you wish.'}
    rem_html = ''.join(f'<li>{T(REM_HI[k], REM_EN[k])} ({lg.pl(p)})</li>' for k, p in rems)
    top_html = ''.join(
        f'<li>{T(w["label_hi"], w["label_en"])}: {lg.ym(w["start"])} – {lg.ym(w["end"])} {cpill(w["conf"])}'
        + (pill('very7', T('बहुत मज़बूत', 'Very strong')) if w.get('very_strong') else '') + '</li>'
        for w in top5)
    bsum = (f'<div class="sum"><h3 class="s" style="margin-top:0">{T("पाँच मुख्य खिड़कियाँ", "Five main windows")}</h3>'
            + (f'<ol>{top_html}</ol>' if top_html else f'<p>{P("कोई आगे की खिड़की नहीं बनी।", "No upcoming window was formed.")}</p>')
            + f'<h3 class="s">{T("तीन वैकल्पिक उपाय", "Three optional remedies")}</h3><ol>{rem_html}</ol>'
            + f'<p class="small">{P("ये उपाय इच्छा से हैं, गारंटी नहीं। स्वास्थ्य, क़ानून या पैसे के फ़ैसले इन पर न लें।", "These remedies are optional, not guarantees. Do not base health, legal or financial decisions on them.")}</p>'
            + f'<p><a class="icsbtn" data-kv3="ics" href="#">{T("मुख्य तिथियों का कैलेंडर डाउनलोड करें (.ics)", "Download a calendar of key dates (.ics)")}</a></p></div>')
    ssum = S('summary', 3, 'एक पृष्ठ का सार', 'One-page summary', bsum)

    # ---------------- 4 KP yes/no
    ANS = {'yes': ('हाँ', 'Yes'), 'no': ('स्पष्ट नहीं / नहीं', 'No'), 'unclear': ('स्पष्ट नहीं', 'Not clearly')}
    # map 'no' display slightly softer in Hindi already
    bkp = f'<p>{P("कृष्णमूर्ति पद्धति (KP) के अनुसार संबंधित भाव के कस्प के उप-स्वामी से “हाँ / स्पष्ट नहीं / नहीं”। यह जन्म-कुंडली का वादा है, समय नहीं। KP प्लासिडस कस्प इस्तेमाल करता है; बाकी रिपोर्ट पूर्ण-राशि भाव पर है। यह एक सरलीकृत नियम है (कस्प उप-स्वामी और उसके नक्षत्र-स्वामी के भाव), पूरी KP स्टार-लॉर्ड श्रृंखला नहीं।", "A “yes / not clearly / no” from the Krishnamurti (KP) cuspal sub-lord of the relevant house. This is a natal promise, not a timing. KP uses Placidus cusps; the rest of this report uses whole-sign houses. The rule is simplified (the cusp sub-lord and its star-lord’s houses), not the full KP star-lord chain.")}</p>'
    if kp:
        rows = ''
        for key, spec in KP_Q.items():
            a = kp[key]
            cls = 'ans-yes' if a['ans']=='yes' else 'ans-no' if a['ans']=='no' else 'ans-unclear'
            rows += (f'<tr><td>{T(spec["hi"], spec["en"])}</td><td class="{cls}">{T(*ANS[a["ans"]])}</td>'
                     f'<td>{lg.pl(a["star"])} / {lg.pl(a["sub"])}</td><td>{cpill(a["conf"])}</td></tr>')
        bkp += f'<div class="tw"><table class="t7"><tr><th>{T("विषय", "Theme")}</th><th>{T("वादा", "Promise")}</th><th>{T("नक्षत्र / उप-स्वामी", "Star / sub-lord")}</th><th>{T("भरोसा", "Confidence")}</th></tr>{rows}</table></div>'
    else:
        bkp += f'<p class="warn">{P("KP कस्प इस बार गणना नहीं हो सके।", "KP cusps could not be computed this time.")}</p>'
    skp = S('kp', 4, 'KP कस्प उप-स्वामी: हाँ या नहीं', 'KP cuspal sub-lord: yes or no', bkp)

    # ---------------- 9 family
    bfam = f'<p>{P("माता-पिता नवम/चतुर्थ भाव और द्वादशांश (D12) से, भाई-बहन तृतीय/एकादश और द्रेष्काण (D3) से, संतान पंचम और सप्तमांश (D7) से। ये संबंधों पर ध्यान वाले समय हैं, किसी की मृत्यु या बीमारी की भविष्यवाणी नहीं।", "Parents from the 9th/4th and D12, siblings from the 3rd/11th and D3, children from the 5th and D7. These are periods that highlight those relationships, not predictions of anyone’s death or illness.")}</p>'
    for fk, spec in FAMILY.items():
        bfam += render_wins(fam[fk], spec['hi'], spec['en'], '', '')
    if sibs is not None:
        bfam += f'<p class="note">{P(f"आपने भाई-बहन: {sibs} बताया। खिड़कियाँ संबंधों के समय के रूप में पढ़ें।", f"You reported {sibs} sibling(s). Read the windows as relationship periods.")}</p>'
    if kids is not None:
        bfam += f'<p class="note">{P(f"आपने संतान: {kids} बताई।", f"You reported {kids} child(ren).")}</p>'
    sfam = S('family', 9, 'परिवार की समयरेखा', 'Family timeline', bfam)

    # ---------------- 10 money / career
    SIDE = {'service': ('नौकरी / सेवा की ओर', 'towards a job or service'),
            'business': ('व्यापार / स्व-उद्यम की ओर', 'towards business or self-employment'),
            'mixed': ('मिश्रित संकेत', 'mixed indications')}
    bmon = f'<p>{P("आय द्वितीय, एकादश और दशमांश (D10) से; कम आय या कर्ज़-भुगतान वाले साल षष्ठ, अष्टम, द्वादश से। “कमज़ोर साल” का अर्थ क़र्ज़ की भविष्यवाणी नहीं, दबाव या भुगतान का समय है।", "Income from the 2nd, 11th and D10; lean or repayment-heavy years from the 6th, 8th and 12th. A “lean year” is not a prediction of debt — it is a period of pressure or repayment.")}</p>'
    stated = jvb.get('stated')
    side_t = T(*SIDE[jvb['side']])
    if stated == 'business' and jvb['side'] == 'service':
        side_t += ' — ' + T('आपने व्यापार बताया, इसलिए खिड़कियाँ व्यापार के रूप में पढ़ी गईं।', 'You reported a business, so windows are worded that way.')
    elif stated == 'salaried' and jvb['side'] == 'business':
        side_t += ' — ' + T('आपने नौकरी बताई, इसलिए खिड़कियाँ नौकरी के रूप में पढ़ी गईं।', 'You reported a salaried job, so windows are worded that way.')
    bmon += f'<p>{P("दशमांश, द्वितीय और एकादश से संकेत: ", "From D10, the 2nd and the 11th the chart leans ")}<b>{side_t}</b> · D10 {T("दशमेश", "10th lord")} {lg.pl(jvb["d10_lord"])}.</p>'
    bmon += render_wins(inc, 'आय के अच्छे समय', 'Income peaks', '', '')
    bmon += render_wins(lean, 'कम आय या भुगतान के साल', 'Lean or repayment-heavy years', '', '')
    smon = S('money', 10, 'धन और करियर', 'Money and career', bmon)

    # ---------------- 11 health (gentle)
    bhl = f'<div class="warn">{P("<b>डॉक्टर से सलाह लें।</b> यह खंड बीमारी या मृत्यु की भविष्यवाणी नहीं करता। यहाँ केवल कम ऊर्जा वाले समय और शरीर के वे क्षेत्र हैं जिन पर शास्त्रीय कालपुरुष से सामान्य ध्यान दिया जाता है। किसी भी लक्षण पर चिकित्सक से मिलें।", "<b>Please consult a doctor.</b> This section does not predict disease or death. It only marks lower-vitality periods and body areas that classical Kalapurusha associations flag for general care. See a physician for any symptom.")}</div>'
    bhl += f'<p>{P(f"लग्न से शरीर क्षेत्र: {area_l[1]}। षष्ठ भाव से: {area_6[1]}। इन्हें सामान्य सतर्कता के रूप में पढ़ें।", f"From the lagna, the body area is the {area_l[0]}. From the 6th house: the {area_6[0]}. Read these as general areas to take care of.")}</p>'
    bhl += render_wins(hwins, 'कम ऊर्जा वाले समय', 'Lower-vitality periods',
                       'ये समय थकान या कम ऊर्जा से जुड़े हो सकते हैं, किसी रोग के नाम के साथ नहीं।',
                       'These periods may coincide with lower energy or vitality, not with any named disease.')
    if health == 'ongoing':
        bhl += f'<p class="note">{P("आपने चल रही स्वास्थ्य स्थिति बताई: खिड़कियाँ आराम और जाँच के समय के रूप में पढ़ें, नए रोग के रूप में नहीं।", "You reported an ongoing condition: read the windows as times for rest and check-ups, not as a new disease.")}</p>'
    shl = S('health', 11, 'स्वास्थ्य: कम ऊर्जा वाले समय', 'Health: lower-vitality periods', bhl)

    # ---------------- 12 muhurta
    bmu = f'<p>{P("आने वाले 18 महीनों में विवाह, संपत्ति और व्यापार शुरू करने के लिए अपेक्षाकृत अनुकूल महीने। यह एक शुभ मुहूर्त (एक तारीख़) का चुनाव नहीं है — केवल वे महीने जिनमें दशा और गुरु का गोचर साथ देते हैं।", "Relatively favourable months in the next 18 months to start looking at marriage, property or business. This is not the election of a single muhurta date — only months where the dasha and Jupiter’s transit give support.")}</p>'
    MUH = {'marriage': ('विवाह की योजना', 'Marriage plans'), 'property': ('संपत्ति की योजना', 'Property plans'), 'business': ('व्यापार की योजना', 'Business plans')}
    for k, (hi, en) in MUH.items():
        rows = muh.get(k) or []
        bmu += f'<h3 class="s">{T(hi, en)}</h3>'
        if not rows:
            bmu += f'<p class="small">{P("इस अवधि में स्पष्ट अनुकूल महीना नहीं मिला।", "No clearly favourable month was found in this period.")}</p>'
        for r in rows:
            bmu += f'<div class="win"><div class="when">{lg.ym(r["start"])} {cpill(r["conf"])}</div></div>'
    smu = S('muhurta', 12, 'आने वाले अनुकूल महीने', 'Favourable months ahead', bmu)

    # ---------------- 15 feedback
    past_flat = [w for w in flat if w['past']]
    fb_items = ''
    for i, w in enumerate(past_flat):
        rec = any((m.get('kind')==w['kind'] and int(m.get('year') or 0)==w['start'].year) for m in feedback)
        fb_items += (f'<label><input type="checkbox" class="v7tick" data-kind="{w["kind"]}" data-year="{w["start"].year}" data-month="{w["start"].month}" {"checked" if rec else ""}> '
                     f'{T(w["label_hi"], w["label_en"])}: {lg.ym(w["start"])} – {lg.ym(w["end"])} {cpill(w["conf"])}</label>')
    bfb = f'<div class="fb" id="v7fb"><p>{P("जो पिछली खिड़कियाँ आपके जीवन से मिलीं, उन्हें चिह्नित करें। रिपोर्ट जन्म-समय जाँच और भरोसे का स्तर दोबारा निकालेगी। आपके टिक unlock टोकन से जुड़कर रखे जाते हैं, नाम या जन्म-विवरण के साथ नहीं, और टोकन खत्म होने पर मिट जाते हैं।", "Tick the past windows that matched your life. The report will recalculate the birth-time check and the confidence levels. Your ticks are stored against the unlock token only, not with your name or birth details, and lapse when the token expires.")}</p>'
    if fb_items:
        bfb += fb_items + f'<p><button type="button" class="icsbtn" data-kv3="feedback">{T("मिलान भेजें और रिपोर्ट दोबारा बनाएँ", "Send matches and rebuild the report")}</button></p>'
    else:
        bfb += f'<p class="small">{P("मिलान करने के लिए अभी कोई पिछली खिड़की नहीं है।", "There is no past window to match yet.")}</p>'
    bfb += '</div>'
    sfb = S('feedback', 15, 'आपके जीवन से मिलान', 'Check against your life', bfb)

    import json as _json
    v7payload = dict(
        windows=[{'kind': w['kind'], 'start': w['start'].isoformat(), 'end': w['end'].isoformat(),
                  'conf': w['conf'], 'past': w['past'], 'label_en': KIND[w['kind']]['en'], 'label_hi': KIND[w['kind']]['hi']}
                 for kd in PRED_KINDS for w in allw[kd]],
        muhurta={k: [{'start': r['start'].isoformat(), 'end': r['end'].isoformat(), 'conf': r['conf']} for r in rows]
                 for k, rows in muh.items()},
        top=[{'kind': w['kind'], 'start': w['start'].isoformat(), 'end': w['end'].isoformat(), 'conf': w['conf']} for w in top5],
    )
    data_tag = f'<script type="application/json" id="v7data">{_x(_json.dumps(v7payload, ensure_ascii=False))}</script>'

    # ---------------- 16 method + limits
    lims = [P('यह रिपोर्ट नियमों से बनी है, किसी ज्योतिषी के हाथ से नहीं। “भरोसा ऊँचा” का अर्थ है कि कई ज्योतिषीय इशारे एक साथ मिलते हैं, यह नहीं कि घटना पक्की है।', 'This report is rule-based, not hand-written by an astrologer. “High confidence” means several astrological signals agree, not that an event is certain.'),
            P('किसी एक व्यक्ति के जीवन की सटीक तारीख़ें बताना संभव नहीं है। खिड़कियाँ कुछ हफ़्तों से कुछ महीनों की होती हैं और कई बार किसी खिड़की में कुछ नहीं होता।', 'Exact dates in one person’s life cannot be predicted. Windows are weeks to months long, and sometimes nothing happens in a window.'),
            P(f'जन्म-समय सुधार ±2 घंटे में पहले मोटे चरण में, फिर हर {STEP} मिनट पर होता है, आपकी दी हुई घटनाओं (और उनकी पक्का/लगभग-पक्का वज़न) पर। घटनाओं के साल/महीने ग़लत हों तो सुधरा समय भी ग़लत होगा।', f'Rectification first scans ±2 hours, then every {STEP} minutes near the best fit, using the events you entered and the certainty you marked. If an event’s year or month is wrong, the corrected time will be wrong too.'),
            P('तीसरी समय-पद्धति चर दशा (के.एन. राव क्रम) है; अन्य जैमिनी विधियाँ (चार दशा आदि) नहीं जोड़ी गईं। वर्षेश्वर पंचवर्गीय-बल की पूरी गणना के बिना चुना गया है; महीने मुद्दा और गोचर से ग्रेड हैं, पूरे मास-प्रवेश नहीं। जन्म-समय जाँच केवल ±2 घंटे तक है और गलत घटना-तारीख़ों से प्रभावित हो सकती है। KP हाउस प्लासिडस कस्प पर आधारित है, जबकि बाकी रिपोर्ट पूर्ण-राशि भाव इस्तेमाल करती है।', 'The third timing system is Chara dasha (K.N. Rao progression); other Jaimini methods (such as Chara karaka dasha) are not included. The year lord is chosen without the full Panchavargeeya-bala calculation; months are graded from Mudda and transits, not from a full Maasa-pravesh chart. Birth-time correction only searches ±2 hours and is sensitive to wrong event dates. KP uses Placidus cusps, while the rest of the report uses whole-sign houses.'),
            P('मृत्यु, आयु या बीमारी की कोई भविष्यवाणी नहीं की जाती। स्वास्थ्य, क़ानून या पैसे के फ़ैसले इस रिपोर्ट पर न लें।', 'No prediction of death, lifespan or disease is made. Do not base health, legal or financial decisions on this report.')]
    b9 = f'<ul class="pts">' + ''.join(f'<li>{x}</li>' for x in lims) + '</ul>'
    b9 += (f'<div class="disc">{P("<b>ज़रूरी सूचना:</b> यह रिपोर्ट केवल मार्गदर्शन और आध्यात्मिक रुचि के लिए है। ज्योतिष एक पारंपरिक विश्वास-पद्धति है; इसके फल प्रमाणित नहीं किए जा सकते और किसी परिणाम की गारंटी नहीं दी जाती। यह कंप्यूटर द्वारा बनी रिपोर्ट है। जीवन के महत्वपूर्ण निर्णयों के लिए किसी योग्य ज्योतिषी से परामर्श अवश्य लें।", "<b>Disclaimer:</b> This report is for guidance and spiritual interest only. Astrology is a traditional belief system; its results cannot be verified and no outcome is guaranteed. This is a computer-generated report. For important life decisions, please consult a qualified astrologer.")}'
           f'<br><br>© Shubham Kedia</div>')
    s9 = S('method', 16, 'पद्धति और सीमाएँ', 'Method and limits', b9)

    body_ = cover + glance + s1 + s2 + ssum + skp + s3 + s4 + s5 + s6 + sfam + smon + shl + smu + s7 + s8 + sfb + s9 + data_tag
    title = T(f'{nm_hi} · जीवन-समयरेखा (V7)', f'{nm_en} · Life timeline (V7)')
    html = (f'<!doctype html><html lang="{"en" if L == "en" else "hi"}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{_x(title)}</title>'
            '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            '<link href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;600;700&family=Noto+Sans+Devanagari:wght@400;600;700&family=Noto+Serif:wght@400;700&family=Noto+Serif+Devanagari:wght@400;700&display=swap" rel="stylesheet">'
            f'<style>{CSS}</style></head><body>{body_}</body></html>')
    class _R: pass
    R = _R(); R.rect = rect; R.years = years; R.windows = allw; R.used = used; R.sav = sav
    R.kp = kp; R.family = fam; R.muhurta = muh; R.top = top5; R.ics = to_ics(
        [dict(w, label_en=KIND[w['kind']]['en']) for kd in PRED_KINDS for w in allw[kd]], muh, nm_en, now)
    return html, R
