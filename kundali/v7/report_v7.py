"""V7 Life timeline report.
Same calculation base as the other versions: Swiss Ephemeris, Lahiri ayanamsa, whole-sign houses, mean node,
true-sidereal-year Vimshottari. On top of that:
 (a) optional birth-time rectification from 4-6 known past events (search +-30 min, 2-min steps);
 (b) event timing: Vimshottari to pratyantar level + Jupiter/Saturn double transit + D9/D10/D7/D4;
 (c) Yogini dasha cross-check: a window is "strong" only when both dasha systems point to it;
 (d) Sarvashtakavarga + Varshphal (Tajik annual chart: annual ascendant and Muntha) grade every year;
 (e) optional life questionnaire, used to avoid predicting things that are already false;
 (f) year-by-year table from birth to age 80, past years marked "check against your life";
 (g) high / medium / low confidence on every prediction; no death or disease predictions.
Everything is rule-based and computed at request time; nothing is stored."""
import datetime as dt, html as _h, math, bisect
from ..engine import (Chart, PL, SIGNS_HI, PL_HI, LORD, NAK, NAK_HI, YOGINI, yogini, varga_sign, body, asc_of, to_local)
from ..lex import SIGN_EN, MON_EN
MON_HI = ['जनवरी', 'फ़रवरी', 'मार्च', 'अप्रैल', 'मई', 'जून', 'जुलाई', 'अगस्त', 'सितंबर', 'अक्टूबर', 'नवंबर', 'दिसंबर']
YOG_HI = {y[0]: y[1] for y in YOGINI}; YOG_PL = {y[0]: y[2] for y in YOGINI}
SPAN = 30          # rectification window, minutes either side
STEP = 2           # minutes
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

def score_at(cc, D, sig, kind, t):
    md, ad, pd = D.at(t)
    ds = (0.5 * dweight(cc, sig, md) + 1.0 * dweight(cc, sig, ad) + 0.7 * dweight(cc, sig, pd)) / 4.0
    jt, st = transit_touch(cc, kind, t)
    ts = 1.0 if (jt and st) else 0.4 if (jt or st) else 0.0
    ym, ya = D.yog(t)
    yw = max(dweight(cc, sig, YOG_PL[ya]), 0.7 * dweight(cc, sig, YOG_PL[ym]))
    ys = 1.0 if yw >= 2 else 0.5 if yw >= 1 else 0.0
    vim_ok = dweight(cc, sig, ad) >= 2.5 and (dweight(cc, sig, md) + dweight(cc, sig, pd)) >= 2.5
    yog_ok = dweight(cc, sig, YOG_PL[ya]) >= 2.5
    return dict(ds=ds, ts=ts, ys=ys, jt=jt, st=st, vim_ok=vim_ok, yog_ok=yog_ok, lords=(md, ad, pd), yog=(ym, ya),
                total=ds + ts + 0.5 * ys)

def confidence(r):
    n = int(r['vim_ok']) + int(r['jt'] and r['st']) + int(r['yog_ok'])
    return 'high' if (n == 3 and r['ds'] >= 1.0) else 'medium' if n >= 2 else 'low'

def ev_date(e):
    return dt.datetime(e['year'], e.get('month') or 7, 15 if e.get('month') else 1, 12)

# ------------------------------------------------------------------ (a) rectification
def rectify(inp, base_local, events, gender):
    evs = [e for e in (events or []) if e.get('kind') in KIND]
    out = dict(done=False, n=len(evs), offset=0, conf=None, used=base_local, table=[], reason=None)
    if len(evs) < MIN_EVENTS:
        out['reason'] = 'few' if evs else 'none'
        return out
    evs = [e for e in evs if base_local.year <= e['year'] <= base_local.year + 100]
    if len(evs) < MIN_EVENTS:
        out['reason'] = 'bad_dates'; return out
    res = []
    for off in range(-SPAN, SPAN + 1, STEP):
        loc = base_local + dt.timedelta(minutes=off)
        cc = mkchart(inp, loc); D = Dasha(cc); tot = 0.0
        for e in evs:
            sig = significators(cc, e['kind'], gender)
            r = score_at(cc, D, sig, e['kind'], ev_date(e))
            tot += r['total'] * (1.0 if e.get('month') else 0.6)
        res.append((off, tot / len(evs), cc.lagna, varga_sign(cc.asc, 9), varga_sign(cc.asc, 10)))
    best = max(res, key=lambda x: (round(x[1], 6), -abs(x[0])))
    s0 = next(x for x in res if x[0] == 0)[1]
    gain = (best[1] - s0) / max(s0, 0.05)
    plateau = [x[0] for x in res if x[1] >= best[1] * 0.97]
    width = (max(plateau) - min(plateau)) if plateau else 0
    exact = sum(1 for e in evs if e.get('month'))
    # conservative: a shift is accepted only with a clear gain; "high" needs six dated events
    if best[0] == 0 or gain < 0.10:
        conf = 'medium' if (best[0] == 0 and exact >= MIN_EVENTS) else 'low'
        off = 0
    else:
        conf = 'high' if (len(evs) >= 6 and exact >= 6 and gain >= 0.25) else 'medium' if (exact >= MIN_EVENTS) else 'low'
        off = best[0] if conf in ('high', 'medium') else 0
    out.update(done=True, offset=off, best=best[0], conf=conf, gain=gain, width=width, s0=s0, sbest=best[1],
               used=base_local + dt.timedelta(minutes=off), table=sorted(res, key=lambda x: -x[1])[:6], evs=evs)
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
def windows(cc, D, kind, gender, birth, now, life):
    sig = significators(cc, kind, gender); k = KIND[kind]
    a0, a1 = k['age']
    lo = birth + dt.timedelta(days=365.25 * a0); hi = birth + dt.timedelta(days=365.25 * min(a1, AGE_MAX))
    cand = []
    for a, b, key in D.lv[3]:
        if b < lo or a > hi: continue
        mid = a + (b - a) / 2
        r = score_at(cc, D, sig, kind, mid)
        if r['vim_ok'] or r['total'] >= 1.4:
            cand.append((r['total'], a, b, mid, r))
    cand.sort(key=lambda x: -x[0]); picked = []
    for c in cand:
        if all(abs((c[3] - p[3]).days) > 600 for p in picked): picked.append(c)
        if len(picked) >= 5: break
    picked.sort(key=lambda x: x[1])
    out = []
    for tot, a, b, mid, r in picked:
        out.append(dict(kind=kind, start=a, end=b, mid=mid, r=r, conf=confidence(r), strong=r['vim_ok'] and r['yog_ok'], past=b < now))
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
    rect = rectify(inp, base, events, gender)
    used = rect['used']
    cc = computed[0] if (computed and rect['offset'] == 0) else mkchart(inp, used)
    D = Dasha(cc); sav = sav_of(cc)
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
            w, _ = windows(cc, D, kd, gender, birth, now, life); w = [x for x in w if x['past']]
        else:
            w, _ = windows(cc, D, kd, gender, birth, now, life)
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
        evs = [w for kd in allw for w in allw[kd] if start <= w['mid'] < end]
        years.append(dict(age=age, start=start, end=end, mid=mid, vp=vp, g=g, evs=evs,
                          past=end < now, now=start <= now < end, rep=[e for e in events if e['year'] == start.year or e['year'] == end.year and (e.get('month') or 7) < end.month]))
    ythis = next((y for y in years if y['now']), None)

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
          (T('जन्म-समय', 'Birth time'), rect_line)]
    if ythis: gl.append((T('इस साल का ग्रेड', 'This year'), pill('g-' + ythis['g']['grade'], T(*GRADE[ythis['g']['grade']])) + ' ' + cpill(ythis['g']['conf'])))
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
            b1 += f'<p class="note">{P(f"आपकी {rect["n"]} घटनाओं से ±{SPAN} मिनट में हर {STEP} मिनट पर जाँच की गई। सबसे अच्छा मेल {tm(used)} पर मिला ({rect["offset"]:+d} मिनट)। यह रिपोर्ट इसी सुधरे समय पर बनी है।", f"Your {rect["n"]} events were tested against every {STEP}-minute step within ±{SPAN} minutes. The best fit is {tm(used)} ({rect["offset"]:+d} min). This report uses the corrected time.")} {cpill(rect["conf"])}</p>'
        elif rect.get('best', 0) and rect['conf'] == 'low':
            b1 += f'<p class="warn">{P(f"सबसे अच्छा मेल {rect["best"]:+d} मिनट पर मिला, पर अंतर बहुत छोटा या अस्थिर है, इसलिए दिया गया समय ही रखा गया।", f"The best fit was at {rect["best"]:+d} min, but the margin is small or unstable, so the entered time was kept.")} {cpill("low")}</p>'
        else:
            b1 += f'<p class="note">{P(f"आपकी {rect["n"]} घटनाओं से ±{SPAN} मिनट में जाँच की गई। दिया गया समय उतना ही अच्छा या बेहतर बैठता है, इसलिए वही रखा गया।", f"Your {rect["n"]} events were tested within ±{SPAN} minutes. The entered time fits as well as or better than any nearby time, so it was kept.")} {cpill(rect["conf"])}</p>'
        rows = ''.join(f'<tr><td>{o:+d} {T("मि.", "min")}</td><td>{tm(base + dt.timedelta(minutes=o))}</td><td>{sc:.2f}</td><td>{lg.sg(l1)}</td><td>{lg.sg(n9)}</td><td>{lg.sg(n10)}</td></tr>' for o, sc, l1, n9, n10 in rect['table'])
        b1 += (f'<div class="tw"><table class="t7"><tr><th>{T("अंतर", "Shift")}</th><th>{T("समय", "Time")}</th><th>{T("मेल अंक", "Fit score")}</th><th>{T("लग्न", "Asc")}</th><th>D9</th><th>D10</th></tr>{rows}</table></div>'
               f'<p class="small">{P("मेल अंक = हर घटना की तारीख़ पर दशा (महादशा, अंतर्दशा, प्रत्यंतर), गुरु-शनि का दोहरा गोचर और योगिनी दशा, उस घटना के भाव और वर्ग-कुंडली से कितने मेल खाते हैं। यह एक नियम-आधारित अनुमान है, प्रमाण नहीं।", "Fit score = how well the dasha (maha, antar, pratyantar), the Jupiter–Saturn double transit and the Yogini dasha at each event date match that event’s house and divisional chart. It is a rule-based estimate, not proof.")}</p>')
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
    b2 = (f'<ul class="pts"><li>{P("<b>भरोसा ऊँचा</b>: विंशोत्तरी दशा, गुरु-शनि का दोहरा गोचर और योगिनी दशा तीनों एक साथ इशारा करते हैं।", "<b>High confidence</b>: the Vimshottari dasha, the Jupiter–Saturn double transit and the Yogini dasha all point the same way.")}</li>'
          f'<li>{P("<b>मध्यम</b>: तीन में से दो इशारे मिलते हैं। <b>कम</b>: केवल एक इशारा।", "<b>Medium</b>: two of the three agree. <b>Low</b>: only one points there.")}</li>'
          f'<li>{P("<b>मज़बूत (दोनों दशाएँ)</b>: केवल तब लिखा है जब विंशोत्तरी और योगिनी दोनों दशाएँ उसी विषय की ओर इशारा करें।", "<b>Strong (both dashas)</b> is shown only when the Vimshottari and the Yogini dasha both point to the same theme.")}</li>'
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
    s3 = S('dasha', 3, 'विंशोत्तरी दशा (प्रत्यंतर तक)', 'Vimshottari dasha (to pratyantar level)', b3)

    # ---------------- 4 Yogini cross-check
    yrows = ''
    for a, b, k in D.yv[1]:
        if b < birth: continue
        if a > birth + dt.timedelta(days=365.25 * (AGE_MAX + 1)): break
        yrows += f'<tr{" class=now" if a <= now < b else ""}><td>{T(YOG_HI[k[0]], k[0])} ({lg.pl(YOG_PL[k[0]])})</td><td>{lg.d(max(a, birth))}</td><td>{lg.d(b)}</td></tr>'
    b4 = f'<p>{P("योगिनी दशा (36 साल का चक्र, 8 योगिनियाँ) दूसरी, स्वतंत्र समय-पद्धति है। हर योगिनी का एक ग्रह-स्वामी है। जब विंशोत्तरी और योगिनी दोनों के स्वामी उसी विषय के ग्रह हों, तभी उस समय को “मज़बूत (दोनों दशाएँ)” कहा गया है। जैमिनी चर दशा इस रिपोर्ट में नहीं जोड़ी गई।", "The Yogini dasha (a 36-year cycle of 8 yoginis) is a second, independent timing system. Each yogini has a planet as its lord. A window is called “strong (both dashas)” only when the Vimshottari and the Yogini lords both belong to that theme. Jaimini Chara dasha is not included in this report.")}</p>'
    b4 += f'<div class="tw"><table class="t7"><tr><th>{T("योगिनी (स्वामी)", "Yogini (lord)")}</th><th>{T("से", "From")}</th><th>{T("तक", "To")}</th></tr>{yrows}</table></div>'
    s4 = S('yogini', 4, 'योगिनी दशा से मिलान', 'Yogini dasha cross-check', b4)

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
    s5 = S('vargas', 5, 'प्रयुक्त वर्ग-कुंडलियाँ: D9, D10, D7, D4', 'Divisional charts used: D9, D10, D7, D4', b5)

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
            tags = cpill(wd['conf']) + (pill('strong7', T('मज़बूत (दोनों दशाएँ)', 'Strong (both dashas)')) if wd['strong'] else '') + (pill('past', T('बीता हुआ: अपने जीवन से मिलाएँ', 'Past: check against your life')) if wd['past'] else '')
            why = (T('दशा', 'Dasha') + ': ' + ' – '.join(lg.pl(p) for p in r['lords']) + ' · ' + T('योगिनी', 'Yogini') + ': ' + T(YOG_HI[r['yog'][1]], r['yog'][1]) +
                   ' · ' + T('गुरु', 'Jupiter') + (' ✓' if r['jt'] else ' –') + ' ' + T('शनि', 'Saturn') + (' ✓' if r['st'] else ' –'))
            b6 += f'<div class="win"><div class="when">{when} · {T("आयु", "age")} {age} {tags}</div><div class="why">{why}</div>' + (f'<div class="small">{P(*note)}</div>' if note else '') + '</div>'
        b6 += '</div>'
    b6 += f'<p class="small">{P("माता-पिता के निधन या बीमारी जैसी बातें केवल जन्म-समय जाँचने के लिए (आपकी दी हुई पिछली घटनाओं के रूप में) इस्तेमाल होती हैं; इनकी भविष्यवाणी नहीं की जाती।", "Events such as a parent’s death or an illness are used only to check the birth time (as past events you entered); they are never predicted.")}</p>'
    s6 = S('events', 6, 'घटनाओं का समय', 'Event timing', b6)

    # ---------------- 7 year by year
    yt = ''
    for y in years:
        g = y['g']; vp = y['vp']
        st = ' ispast' if y['past'] else ' isnow' if y['now'] else ''
        lab = pill('past', T('अपने जीवन से मिलाएँ', 'check against your life')) if y['past'] else (pill('now', T('यह साल', 'this year')) if y['now'] else '')
        evs = ''
        for wd in y['evs']:
            hi_, en_, _n = label_for(wd)
            evs += f'<div class="ev">• {T(hi_, en_)} {cpill(wd["conf"])}{pill("strong7", T("दोनों दशाएँ", "both dashas")) if wd["strong"] else ""}</div>'
        for e in y['rep']:
            evs += f'<div class="ev small">◦ {T("आपने बताया", "You reported")}: {T(KIND[e["kind"]]["hi"], KIND[e["kind"]]["en"])}</div>'
        sav_t = (f' · SAV {g["jp"]}/{g["sp"]}' if g['jp'] is not None else '')
        yt += (f'<div class="yr{st}"><div class="y">{y["start"].year}<small>{T("आयु", "age")} {y["age"]}</small></div><div class="d">'
               f'<div>{pill("g-" + g["grade"], T(*GRADE[g["grade"]]))}{cpill(g["conf"])} {lab}</div>'
               f'<div class="m">{lg.pl(g["md"])}–{lg.pl(g["ad"])} · {T("गुरु", "Ju")} {(g["J"] - cc.lagna) % 12 + 1} · {T("शनि", "Sa")} {(g["S"] - cc.lagna) % 12 + 1}{sav_t} · {T("मुंथा", "Muntha")} {vp["mh"]}</div>{evs}</div></div>')
    b7 = (f'<p>{P("हर पंक्ति एक जन्मदिन से अगले जन्मदिन (सूर्य की वापसी) तक का साल है। “गुरु 5” का अर्थ है गुरु उस साल लग्न से पाँचवें भाव में; SAV उन राशियों के सर्वाष्टक अंक (गुरु/शनि) हैं, 28 से ऊपर आसान माना जाता है; मुंथा वर्षफल कुंडली में मुंथा का भाव है।", "Each row is one year from a birthday to the next (Sun return). “Ju 5” means Jupiter is in the 5th house from the ascendant that year; SAV is the Sarvashtakavarga points of those signs (Jupiter/Saturn), above 28 is considered easier; Muntha is the Muntha’s house in the annual (Varshphal) chart.")}</p>'
          f'<div class="yt">{yt}</div>')
    s7 = S('years', 7, 'साल-दर-साल: जन्म से 80 वर्ष तक', 'Year by year: birth to age 80', b7)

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
        vrows += f'<tr><td>{lg.d(vp["start"])}</td><td>{lg.sg(vp["alag"])}</td><td>{lg.sg(vp["muntha"])} · {vp["mh"]}</td><td>{lg.pl(vp["lord"])} · {vp["lordh"]}</td><td>{T(*GRADE[y["g"]["grade"]])}</td></tr>'
    b8 += f'<h3 class="s">{T("वर्षफल (ताजिक वार्षिक कुंडली)", "Varshphal (Tajik annual chart)")}</h3>'
    b8 += f'<p>{P("वर्षफल कुंडली उस क्षण की है जब सूर्य जन्म के समय वाली (निरयण) जगह पर लौटता है, जन्म-स्थान के लिए। यहाँ वार्षिक लग्न, मुंथा (जन्म-लग्न से हर साल एक राशि आगे) और वार्षिक लग्न-स्वामी का भाव लिया गया है। पूरी पंचाधिकारी पद्धति से वर्षेश नहीं निकाला गया।", "The Varshphal chart is cast for the moment the Sun returns to its birth (sidereal) position, at the birthplace. It uses the annual ascendant, the Muntha (one sign on from the birth ascendant each year) and the house of the annual ascendant’s lord. The year lord by the full Panchadhikari method is not computed.")}</p>'
    if vrows: b8 += f'<div class="tw"><table class="t7"><tr><th>{T("वर्ष-प्रवेश", "Year starts")}</th><th>{T("वार्षिक लग्न", "Annual Asc")}</th><th>{T("मुंथा · भाव", "Muntha · house")}</th><th>{T("लग्नेश · भाव", "Asc lord · house")}</th><th>{T("ग्रेड", "Grade")}</th></tr>{vrows}</table></div>'
    s8 = S('sav', 8, 'सर्वाष्टकवर्ग और वर्षफल', 'Sarvashtakavarga and Varshphal', b8)

    # ---------------- 9 method + limits
    lims = [P('यह रिपोर्ट नियमों से बनी है, किसी ज्योतिषी के हाथ से नहीं। “भरोसा ऊँचा” का अर्थ है कि कई ज्योतिषीय इशारे एक साथ मिलते हैं, यह नहीं कि घटना पक्की है।', 'This report is rule-based, not hand-written by an astrologer. “High confidence” means several astrological signals agree, not that an event is certain.'),
            P('किसी एक व्यक्ति के जीवन की सटीक तारीख़ें बताना संभव नहीं है। खिड़कियाँ कुछ हफ़्तों से कुछ महीनों की होती हैं और कई बार किसी खिड़की में कुछ नहीं होता।', 'Exact dates in one person’s life cannot be predicted. Windows are weeks to months long, and sometimes nothing happens in a window.'),
            P(f'जन्म-समय सुधार केवल ±{SPAN} मिनट में, {STEP} मिनट के क़दम से, आपकी दी हुई घटनाओं पर होता है। घटनाओं के साल/महीने ग़लत हों तो सुधरा समय भी ग़लत होगा।', f'Rectification searches only ±{SPAN} minutes in {STEP}-minute steps, using the events you entered. If an event’s year or month is wrong, the corrected time will be wrong too.'),
            P('योगिनी दशा से मिलान किया गया है; जैमिनी चर दशा नहीं। वर्षफल सरल रूप में है (वार्षिक लग्न, मुंथा, लग्नेश), पूरी ताजिक पद्धति नहीं।', 'The cross-check uses the Yogini dasha; Jaimini Chara dasha is not included. The Varshphal is simplified (annual ascendant, Muntha, ascendant lord), not the full Tajik method.'),
            P('मृत्यु, आयु या बीमारी की कोई भविष्यवाणी नहीं की जाती। स्वास्थ्य, क़ानून या पैसे के फ़ैसले इस रिपोर्ट पर न लें।', 'No prediction of death, lifespan or disease is made. Do not base health, legal or financial decisions on this report.')]
    b9 = f'<ul class="pts">' + ''.join(f'<li>{x}</li>' for x in lims) + '</ul>'
    b9 += (f'<div class="disc">{P("<b>ज़रूरी सूचना:</b> यह रिपोर्ट केवल मार्गदर्शन और आध्यात्मिक रुचि के लिए है। ज्योतिष एक पारंपरिक विश्वास-पद्धति है; इसके फल प्रमाणित नहीं किए जा सकते और किसी परिणाम की गारंटी नहीं दी जाती। यह कंप्यूटर द्वारा बनी रिपोर्ट है। जीवन के महत्वपूर्ण निर्णयों के लिए किसी योग्य ज्योतिषी से परामर्श अवश्य लें।", "<b>Disclaimer:</b> This report is for guidance and spiritual interest only. Astrology is a traditional belief system; its results cannot be verified and no outcome is guaranteed. This is a computer-generated report. For important life decisions, please consult a qualified astrologer.")}'
           f'<br><br>© Shubham Kedia</div>')
    s9 = S('method', 9, 'पद्धति और सीमाएँ', 'Method and limits', b9)

    body_ = cover + glance + s1 + s2 + s3 + s4 + s5 + s6 + s7 + s8 + s9
    title = T(f'{nm_hi} · जीवन-समयरेखा (V7)', f'{nm_en} · Life timeline (V7)')
    html = (f'<!doctype html><html lang="{"en" if L == "en" else "hi"}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{_x(title)}</title>'
            '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            '<link href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;600;700&family=Noto+Sans+Devanagari:wght@400;600;700&family=Noto+Serif:wght@400;700&family=Noto+Serif+Devanagari:wght@400;700&display=swap" rel="stylesheet">'
            f'<style>{CSS}</style></head><body>{body_}</body></html>')
    class _R: pass
    R = _R(); R.rect = rect; R.years = years; R.windows = allw; R.used = used; R.sav = sav
    return html, R
