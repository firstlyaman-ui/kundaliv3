"""V7 additions: Chara dasha, fuller Varshphal, KP cusps, family/money/health/muhurta, ICS.
All of this is rule-based and computed at request time. See report_v7 for the limits we state."""
from __future__ import annotations
from ..log import skipped as _skipped
import datetime as dt, bisect, hashlib, hmac, json, time
from ..engine import Chart, PL, LORD, NAK, body, asc_of, varga_sign, to_local
from ..lex import SIGN_EN, MON_EN

PL_ID = {0: 'Sun', 1: 'Moon', 2: 'Mars', 3: 'Mercury', 4: 'Jupiter', 5: 'Venus', 6: 'Saturn', 7: 'Rahu', 8: 'Ketu'}
ID_PL = {v: k for k, v in PL_ID.items()}
VIM_Y = {'Ketu': 7, 'Venus': 20, 'Sun': 6, 'Moon': 10, 'Mars': 7, 'Rahu': 18, 'Jupiter': 16, 'Saturn': 19, 'Mercury': 17}
VIM_ORD = ['Ketu', 'Venus', 'Sun', 'Moon', 'Mars', 'Rahu', 'Jupiter', 'Saturn', 'Mercury']
# even-footed (samapada) signs, 0=Aries
EVEN_FOOT = {3, 4, 5, 9, 10, 11}
# one dignity table for the whole app (Sun exalted in Aries, debilitated in Libra)
from ..engine import EXALT as _EX, DEBIL as _DB
EXALT = {k: _EX[k] for k in ('Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn')}
DEBIL = {k: _DB[k] for k in EXALT}
YEAR_DAYS = 365.256363  # true sidereal year, same basis as the rest of the reports
# day / night tri-rashi lords of the annual lagna (Tajika Neelakanthi; same as PyJHora const.tri_rasi_*_lords)
TRI_DAY = {0: 'Sun', 1: 'Venus', 2: 'Saturn', 3: 'Venus', 4: 'Jupiter', 5: 'Moon',
           6: 'Mercury', 7: 'Mars', 8: 'Saturn', 9: 'Mars', 10: 'Jupiter', 11: 'Moon'}
TRI_NIGHT = {0: 'Jupiter', 1: 'Moon', 2: 'Mercury', 3: 'Mars', 4: 'Sun', 5: 'Venus',
             6: 'Saturn', 7: 'Venus', 8: 'Saturn', 9: 'Mars', 10: 'Jupiter', 11: 'Moon'}
CERT_W = {'sure': 1.0, 'fairly': 0.75, 'approx': 0.45}
# kalapurusha body areas by sign, used only as "area of the body to take care of"
BODY_AREA = [
    ('head', 'सिर'), ('face and throat', 'चेहरा और गला'), ('arms and shoulders', 'बाँह और कंधे'),
    ('chest', 'छाती'), ('heart and upper belly', 'हृदय और ऊपरी पेट'), ('digestive area', 'पाचन-क्षेत्र'),
    ('lower belly and kidneys', 'निचला पेट और गुर्दे'), ('private parts and pelvis', 'गुह्य अंग और श्रोणि'),
    ('hips and thighs', 'कूल्हे और जाँघें'), ('knees', 'घुटने'), ('calves and ankles', 'पिंडलियाँ और टखने'),
    ('feet', 'पैर'),
]
FAMILY = {
    'father':   dict(h=[9], kar=['Sun'], vn=12, vh=9, hi='पिता / पितृ-पक्ष', en='Father / paternal side'),
    'mother':   dict(h=[4], kar=['Moon'], vn=12, vh=4, hi='माता / मातृ-पक्ष', en='Mother / maternal side'),
    'siblings': dict(h=[3, 11], kar=['Mercury', 'Mars'], vn=3, vh=3, hi='भाई-बहन', en='Siblings'),
    'children': dict(h=[5], kar=['Jupiter'], vn=7, vh=5, hi='संतान', en='Children'),
}
MONEY_KIND = {
    'income': dict(h=[2, 11], kar=['Jupiter', 'Venus'], vn=10, vh=11, hi='आय', en='Income'),
    'lean':   dict(h=[6, 8, 12], kar=['Saturn', 'Rahu'], vn=10, vh=6, hi='कर्ज़ / कम आय', en='Lean or repayment-heavy'),
}
KP_Q = {
    'marriage': dict(cusp=7, also=(2, 11), hi='विवाह', en='Marriage'),
    'job':      dict(cusp=10, also=(2, 6, 11), hi='नौकरी में बदलाव', en='Job change'),
    'move':     dict(cusp=12, also=(3, 9), hi='विदेश यात्रा', en='Foreign travel'),
    'property': dict(cusp=4, also=(11, 12), hi='संपत्ति', en='Property'),
}


def ev_weight(e):
    c = (e.get('certainty') or '').lower()
    if c in CERT_W:
        w = CERT_W[c]
    else:
        w = 1.0 if e.get('month') else 0.6
    return w


# ------------------------------------------------------------------ Chara (Jaimini, K.N. Rao progression)
def _count(a, b):
    """Number of signs from a to b inclusive."""
    return (b - a) % 12 + 1


MOVABLE, FIXED, DUAL = {0, 3, 6, 9}, {1, 4, 7, 10}, {2, 5, 8, 11}


def rasi_aspects(a, b):
    """Jaimini sign aspect: movable signs aspect fixed signs except the adjacent one, fixed aspect
    movable except the adjacent one, dual signs aspect the other dual signs."""
    if a == b:
        return False
    if a in MOVABLE:
        return b in FIXED and (b - a) % 12 != 1
    if a in FIXED:
        return b in MOVABLE and (a - b) % 12 != 1
    return b in DUAL


def chara_lord(cc, sign):
    """Sign lord for Chara dasha. Scorpio (Mars/Ketu) and Aquarius (Saturn/Rahu) have two lords;
    the stronger one is used (Jaimini rules as taught by K.N. Rao):
    1. if one lord sits in the sign itself and the other does not, the one outside is taken;
    2. the lord joined by more planets;
    3. the lord conjoined or aspected (rasi drishti) by more of Jupiter, Mercury and its own dispositor;
    4. an exalted lord; 5. the lord further advanced in its sign."""
    if sign not in (7, 10):
        return LORD[sign]
    a, b = ('Mars', 'Ketu') if sign == 7 else ('Saturn', 'Rahu')
    sa, sb = cc.sign(a), cc.sign(b)
    if sa == sign and sb != sign:
        return b
    if sb == sign and sa != sign:
        return a
    planets = ('Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu')
    def company(p, sp):
        return sum(1 for q in planets if q != p and cc.sign(q) == sp)
    ca, cb = company(a, sa), company(b, sb)
    if ca != cb:
        return a if ca > cb else b
    def helpers(p, sp):
        n = 0
        for q in ('Jupiter', 'Mercury', LORD[sp]):
            if q == p:
                continue
            sq = cc.sign(q)
            if sq == sp or rasi_aspects(sq, sp):
                n += 1
        return n
    ha, hb = helpers(a, sa), helpers(b, sb)
    if ha != hb:
        return a if ha > hb else b
    from ..engine import EXALT as _E
    ea, eb = sa == _E.get(a), sb == _E.get(b)
    if ea != eb:
        return a if ea else b
    return a if cc.pos[a] % 30 >= cc.pos[b] % 30 else b


def chara_periods(cc, cycles=2):
    """KN Rao Chara dasha: seed = lagna; reverse if the 9th is even-footed.
    Duration = signs from dasha sign to its lord (or the other way if even-footed), minus one;
    12 if the lord sits in the sign; +1 / −1 for exaltation / debilitation of the lord."""
    seed = cc.lagna
    ninth = (seed + 8) % 12
    fwd = ninth not in EVEN_FOOT
    order = [((seed + i) if fwd else (seed - i)) % 12 for i in range(12)]
    def years(sign):
        lord = chara_lord(cc, sign)
        hs = cc.sign(lord)
        n = _count(hs, sign) if sign in EVEN_FOOT else _count(sign, hs)
        n -= 1
        if n <= 0:
            n = 12
        from ..engine import EXALT as _E, DEBIL as _D   # nodes: Rahu exalted Taurus, Ketu Scorpio
        if hs == _E.get(lord):
            n += 1
        elif hs == _D.get(lord):
            n -= 1
        return max(1, n)
    out = []
    t = cc.local
    for cyc in range(cycles):
        for s in order:
            y = years(s)
            end = t + dt.timedelta(days=y * YEAR_DAYS)
            out.append((t, end, s))
            t = end
    return out


class Chara:
    def __init__(s, cc):
        s.maha = chara_periods(cc, cycles=2)
        # antar: 12 equal parts of each maha, same sign order starting from the maha sign
        s.antar = []
        for a, b, ms in s.maha:
            dur = (b - a).total_seconds()
            ninth = (ms + 8) % 12
            fwd = ninth not in EVEN_FOOT
            sub = [((ms + i) if fwd else (ms - i)) % 12 for i in range(12)]
            step = dur / 12.0
            for i, sg in enumerate(sub):
                sa = a + dt.timedelta(seconds=step * i)
                sb = a + dt.timedelta(seconds=step * (i + 1)) if i < 11 else b
                s.antar.append((sa, sb, ms, sg))
        s._ms = [x[0] for x in s.maha]
        s._as = [x[0] for x in s.antar]

    def at(s, t):
        i = bisect.bisect_right(s._as, t) - 1
        if 0 <= i < len(s.antar) and s.antar[i][0] <= t < s.antar[i][1]:
            return s.antar[i][2], s.antar[i][3]
        j = bisect.bisect_right(s._ms, t) - 1
        if 0 <= j < len(s.maha):
            return s.maha[j][2], s.maha[j][2]
        return 0, 0


def chara_ok(cc, C, kind, t, sig_houses):
    """True when the Chara maha or antar sign is one of the theme's houses from the lagna,
    or is occupied/ruled by a strong significator. 'Very strong' requires this plus Vim and Yogini."""
    if C is None:
        return False
    ms, an = C.at(t)
    theme = set()
    for h in sig_houses:
        theme.add((cc.lagna + h - 1) % 12)
    return ms in theme or an in theme


# ------------------------------------------------------------------ KP cuspal sub-lords (Placidus, Lahiri)
def _star_sub(lon):
    """Vimshottari star-lord and sub-lord of a sidereal longitude."""
    lon = lon % 360.0
    nak = int(lon * 60.0 // 800.0)  # 0..26
    off = lon * 60.0 - nak * 800.0
    star = VIM_ORD[nak % 9]
    one = 800.0 / 120.0
    acc = 0.0
    i0 = VIM_ORD.index(star)
    sub = star
    for i in range(9):
        p = VIM_ORD[(i0 + i) % 9]
        nxt = acc + VIM_Y[p] * one
        if off < nxt + 1e-9:
            sub = p
            break
        acc = nxt
    return star, sub


def kp_cusps(cc):
    """Sidereal Placidus cusps (KP convention), degrees."""
    import swisseph as swe
    cusps, ascmc = swe.houses_ex(cc.jd, cc.lat, cc.lon, b'P', swe.FLG_SIDEREAL)
    # this pyswisseph build returns 12 cusps at indices 0..11 (house 1..12)
    if len(cusps) >= 13:
        out = [cusps[i] % 360.0 for i in range(1, 13)]
    else:
        out = [cusps[i] % 360.0 for i in range(12)]
    return out


def kp_promise(cc):
    """Natal 'yes / not clearly / no' from the cuspal sub-lord of houses 7, 10, 12, 4.
    A sub-lord 'signifies' a house if it occupies that house, rules it, or its star-lord
    occupies it (standard KP cusp rule, simplified: no planet-level star-lord chain beyond the cusp)."""
    try:
        cusps = kp_cusps(cc)
    except Exception:
        _skipped()
        return None
    # planet houses from whole-sign would mix systems; for KP we use Placidus bhava of each planet
    def bhava(lon):
        # cusp[i] starts house i+1; find last cusp the lon has passed
        best, dmin = 1, 999
        for i, c in enumerate(cusps, 1):
            d = (lon - c) % 360.0
            if d < dmin:
                dmin, best = d, i
        return best
    occ = {p: bhava(cc.pos[p]) for p in PL}
    ruled = {h: LORD[int(cusps[h - 1] // 30)] for h in range(1, 13)}
    # also houses a planet rules: signs of cusps it lords
    def houses_of(p):
        hs = set()
        if p in occ:
            hs.add(occ[p])
        for h, lord in ruled.items():
            if lord == p:
                hs.add(h)
        return hs

    def signifies(p, wanted):
        hs = houses_of(p)
        # star lord of the planet also
        star, _ = _star_sub(cc.pos[p])
        hs |= houses_of(star)
        return bool(hs & set(wanted))

    out = {}
    for key, spec in KP_Q.items():
        cusp = spec['cusp']
        wanted = {cusp, *spec['also']}
        star, sub = _star_sub(cusps[cusp - 1])
        ok_sub = signifies(sub, wanted)
        ok_star = signifies(star, wanted)
        # Yes: sub-lord signifies the relevant houses. Not clearly: star does, sub does not. No: neither.
        if ok_sub:
            ans, conf = 'yes', 'medium' if ok_star else 'low'
            # high only when both star and sub signify and the sub also occupies/rules the main cusp house
            if ok_star and (spec['cusp'] in houses_of(sub)):
                conf = 'high'
        elif ok_star:
            ans, conf = 'unclear', 'low'
        else:
            ans, conf = 'no', 'low'
        out[key] = dict(ans=ans, conf=conf, star=star, sub=sub, cusp=cusp, houses=sorted(wanted))
    return out


def d60_lagna(cc):
    return varga_sign(cc.asc, 60)


def kp_event_score(cc, kind, kp):
    """0..1 contribution of the natal KP promise and D60 lagna lord to a rectification event."""
    s = 0.0
    if kp and kind in kp:
        a = kp[kind]['ans']
        s += 1.0 if a == 'yes' else 0.35 if a == 'unclear' else 0.0
    # D60 lagna lord among natural karakas of the event
    from . import report_v7 as r
    if kind in r.KIND:
        kar = set(r.KIND[kind]['kar'])
        lord = LORD[d60_lagna(cc)]
        if lord in kar:
            s += 0.5
    return s


# ------------------------------------------------------------------ Varshphal: year lord, Tajik yogas, Mudda, months
def _night(cc, jd):
    """True when the solar return falls at night at the birthplace.

    Uses the Sun's real altitude (upper limb with standard refraction, -0.833 deg).
    The previous whole-sign stand-in was reversed: houses 7-12 are ABOVE the horizon (day)."""
    try:
        import swisseph as swe
        tlon, tlat, tdist = swe.calc_ut(jd, swe.SUN)[0][:3]
        _, _, app_alt = swe.azalt(jd, swe.ECL2HOR, (cc.lon, cc.lat, 0.0), 1013.25, 15.0, (tlon, tlat, tdist))
        return app_alt < -0.833
    except Exception:
        _skipped()
        alag = int(asc_of(jd, cc.lat, cc.lon)[0] // 30)
        sun = int(body(jd, 'Sun')[0] // 30)
        return (sun - alag) % 12 + 1 <= 6


def year_officers(cc, age, vp):
    """The five Tajik officers (Pancha-adhikari) of the year, in classical order, nodes excluded."""
    jd = vp['jd']; alag = vp['alag']; muntha = vp['muntha']
    night = _night(cc, jd)
    sun_s = int(body(jd, 'Sun')[0] // 30)
    moon_s = int(body(jd, 'Moon')[0] // 30)
    cands = [LORD[moon_s if night else sun_s],          # dina-ratri pati
             LORD[cc.lagna],                              # janma lagna lord
             LORD[muntha],                                # muntha lord
             LORD[alag],                                  # varsha lagna lord
             (TRI_NIGHT if night else TRI_DAY)[alag]]     # tri-rashi pati
    seen, uniq = set(), []
    for p in cands:
        if p not in seen and p not in ('Rahu', 'Ketu'):
            seen.add(p); uniq.append(p)
    return uniq, night


def year_lord(cc, age, vp):
    """Varsheshvara (Tajika Neelakanthi): among the five officers, those that aspect the annual
    lagna by Tajik sign aspect (1/3/4/5/7/9/10/11 from the planet) qualify; the strongest of them by
    Panchavargeeya bala is the year lord. If none aspects, the strongest officer is taken."""
    jd = vp['jd']; alag = vp['alag']
    uniq, _night_flag = year_officers(cc, age, vp)
    def aspects_lagna(p):
        sg = int(body(jd, p)[0] // 30)
        return (alag - sg) % 12 + 1 in (1, 3, 4, 5, 7, 9, 10, 11)
    pool = [p for p in uniq if aspects_lagna(p)] or uniq
    try:
        from .tech import panchavargeeya_scores
        sc = panchavargeeya_scores(cc, jd, alag)
        return max(pool, key=lambda p: (sc.get(p, 0), -uniq.index(p)))
    except Exception:
        _skipped()
        def score(p):
            sg = int(body(jd, p)[0] // 30)
            h = (sg - alag) % 12 + 1
            k = 3 if h in (1, 4, 7, 10) else 1 if h in (2, 5, 8, 11) else 0
            d = 2 if sg == EXALT.get(p) else -2 if sg == DEBIL.get(p) else 1 if LORD[sg] == p else 0
            return k + d
        return max(pool, key=score)


def tajik_yogas(cc, vp, ylord):
    """A short list of applying/separating (Ithasala / Easarpha) contacts between the year lord
    and the annual lagna lord or Muntha lord. Speeds from Swiss Ephemeris at the sun-return."""
    jd = vp['jd']
    pairs = [('year-lagna', ylord, LORD[vp['alag']]), ('year-muntha', ylord, LORD[vp['muntha']])]
    out = []
    for label, a, b in pairs:
        if a == b or a in ('Rahu', 'Ketu') or b in ('Rahu', 'Ketu'):
            continue
        la, sa = body(jd, a)
        lb, sb = body(jd, b)
        # faster planet is the one with larger |speed|
        if abs(sa) >= abs(sb):
            fast, fs, fl, slow, ss, sl = a, sa, la, b, sb, lb
        else:
            fast, fs, fl, slow, ss, sl = b, sb, lb, a, sa, la
        sep = (sl - fl) % 360.0
        if sep > 180:
            sep -= 360
        # applying if the faster planet's speed closes the gap
        closing = (sep > 0 and fs > ss) or (sep < 0 and fs < ss)
        dist = abs(sep)
        # count a yoga if within 12° and an aspect angle is nearby
        for ang, name_en, name_hi in ((0, 'conjunction', 'युति'), (60, 'sextile', 'षड्भुज'),
                                      (90, 'square', 'कोण'), (120, 'trine', 'त्रिकोण'), (180, 'opposition', 'विरोध')):
            if abs(dist - ang) <= 8:
                if closing and dist > 0.2:
                    out.append(dict(yoga='ithasala', a=fast, b=slow, aspect=name_en, aspect_hi=name_hi, deg=round(abs(dist - ang), 1)))
                elif not closing and dist > 0.2:
                    out.append(dict(yoga='esarpha', a=fast, b=slow, aspect=name_en, aspect_hi=name_hi, deg=round(abs(dist - ang), 1)))
                break
    return out[:3]


def mudda_year(cc, vp):
    """Mudda (Varsha-Vimshottari) dasha for one Tajik year.

    The first lord advances one step every year: (birth nakshatra number + completed years - 2) mod 9,
    read in Vimshottari order (Tajika Neelakanthi). Periods share the solar year in Vimshottari proportion."""
    start = vp['start']
    nak = int(cc.pos['Moon'] * 60.0 // 800.0)
    age = int(vp.get('age', round((vp['jd'] - cc.jd) / YEAR_DAYS)))
    i0 = (nak + age) % 9
    t = start
    end = start + dt.timedelta(days=YEAR_DAYS)
    out = []
    for i in range(9):
        p = VIM_ORD[(i0 + i) % 9]
        days = VIM_Y[p] / 120.0 * YEAR_DAYS
        te = t + dt.timedelta(days=days)
        if i == 8:
            te = end
        out.append((t, te, p))
        t = te
    return out


def month_grades(cc, D, C, sav, vp, ylord, mudda, now):
    """Twelve solar months from the sun-return, graded from Mudda lord + Jupiter/Saturn transit.
    Not a full Maasa-pravesh chart for each month."""
    from .report_v7 import functional, transit_signs
    rows = []
    start = vp['start']
    for m in range(12):
        a = start + dt.timedelta(days=YEAR_DAYS * m / 12.0)
        b = start + dt.timedelta(days=YEAR_DAYS * (m + 1) / 12.0)
        mid = a + (b - a) / 2
        lord = next((p for x, y, p in mudda if x <= mid < y), ylord)
        fs = functional(cc, lord)
        J, S = transit_signs(mid)
        alag = vp['alag']
        ju = (J - alag) % 12 + 1
        # easy houses 1,4,5,9,10,11
        jt = ju in (1, 4, 5, 9, 10, 11)
        g = 'strong' if (fs >= 0.3 and jt) else 'weak' if (fs <= -0.3 and not jt) else 'average'
        rows.append(dict(i=m, start=a, end=b, mid=mid, lord=lord, grade=g, past=b < now))
    return rows


# ------------------------------------------------------------------ family / money / health / muhurta helpers
def theme_windows(cc, D, C, houses, kar, vn, vh, birth, now, age=(0, 80), n=5, gap=500):
    """Generic window picker for a set of houses + karakas + optional varga, with Chara in the score."""
    from .report_v7 import significators, score_at, confidence, KIND
    # build a temporary kind-like weight
    class _K: pass
    # reuse score_at via a closest existing kind when possible, else a manual sig
    w = {}
    def add(p, v): w[p] = min(4.0, w.get(p, 0) + v)
    for i, H in enumerate(houses):
        f = 1.0 if i == 0 else 0.7
        add(LORD[(cc.lagna + H - 1) % 12], 3 * f)
        for p in PL:
            if cc.sign(p) == (cc.lagna + H - 1) % 12:
                add(p, 2 * f)
    for p in kar:
        add(p, 1.5)
    if vn:
        vl = varga_sign(cc.asc, vn); vs = (vl + vh - 1) % 12
        add(LORD[vs], 2)
        for p in PL:
            if cc.varga(p, vn) == vs:
                add(p, 1)
    lo = birth + dt.timedelta(days=365.25 * age[0])
    hi = birth + dt.timedelta(days=365.25 * min(age[1], 80))
    cand = []
    for a, b, key in D.lv[3]:
        if b < lo or a > hi:
            continue
        mid = a + (b - a) / 2
        # score using a shim: copy score_at maths
        from .report_v7 import dweight, transit_touch, YOG_PL
        md, ad, pd = D.at(mid)
        ds = (0.5 * dweight(cc, w, md) + 1.0 * dweight(cc, w, ad) + 0.7 * dweight(cc, w, pd)) / 4.0
        ym, ya = D.yog(mid)
        yw = max(dweight(cc, w, YOG_PL[ya]), 0.7 * dweight(cc, w, YOG_PL[ym]))
        yog_ok = dweight(cc, w, YOG_PL[ya]) >= 2.5
        vim_ok = dweight(cc, w, ad) >= 2.5 and (dweight(cc, w, md) + dweight(cc, w, pd)) >= 2.5
        ch_ok = chara_ok(cc, C, None, mid, houses)
        total = ds + (0.5 if yog_ok else 0) + (0.4 if ch_ok else 0)
        if vim_ok or total >= 1.2:
            cand.append((total, a, b, mid, dict(vim_ok=vim_ok, yog_ok=yog_ok, chara_ok=ch_ok,
                                                jt=False, st=False, ds=ds, lords=(md, ad, pd), yog=(ym, ya))))
    cand.sort(key=lambda x: -x[0])
    picked = []
    for c in cand:
        if all(abs((c[3] - p[3]).days) > gap for p in picked):
            picked.append(c)
        if len(picked) >= n:
            break
    picked.sort(key=lambda x: x[1])
    out = []
    for tot, a, b, mid, r in picked:
        nsys = int(r['vim_ok']) + int(r['yog_ok']) + int(r['chara_ok'])
        conf = 'high' if nsys == 3 and r['ds'] >= 0.8 else 'medium' if nsys >= 2 else 'low'
        tag = 'very_strong' if nsys == 3 else 'strong' if r['vim_ok'] and r['yog_ok'] else None
        out.append(dict(start=a, end=b, mid=mid, r=r, conf=conf, tag=tag, past=b < now, total=tot))
    return out, w


def job_vs_business(cc, life):
    """A short natal reading from D10, 2nd and 11th. Questionnaire, if given, is respected."""
    d10l = varga_sign(cc.asc, 10)
    tenth = (d10l + 9) % 12
    lord10 = LORD[tenth]
    # natural preference
    service = {'Saturn', 'Sun', 'Mars', 'Moon'}
    business = {'Mercury', 'Venus', 'Jupiter'}
    side = 'business' if lord10 in business else 'service' if lord10 in service else 'mixed'
    # 11th and 2nd lords in D1
    l11, l2 = LORD[(cc.lagna + 10) % 12], LORD[(cc.lagna + 1) % 12]
    if l11 in business and l2 in business:
        side = 'business'
    stated = (life or {}).get('job')
    return dict(side=side, d10_lord=lord10, l11=l11, l2=l2, stated=stated)


def health_windows(cc, D, C, birth, now):
    """Lower-vitality periods only. No disease and no death wording."""
    wins, _ = theme_windows(cc, D, C, [6, 8], ['Saturn', 'Mars'], None, None, birth, now, age=(0, 80), n=6, gap=400)
    lagna_area = BODY_AREA[cc.lagna]
    sixth_area = BODY_AREA[(cc.lagna + 5) % 12]
    return wins, lagna_area, sixth_area


def _no_wedding_month(m0, m1):
    """True when most of the month is closed to weddings by the common rules: the Sun in Sagittarius or Pisces
    (kharmas), or Jupiter or Venus too close to the Sun to be seen (combust). Checked on every fifth day."""
    import swisseph as swe
    days = max(1, (m1 - m0).days); bad = 0; n = 0
    for k in range(2, days, 5):
        t = m0 + dt.timedelta(days=k)
        j = swe.julday(t.year, t.month, t.day, 6.5)
        sun = body(j, 'Sun')[0]; n += 1
        if int(sun // 30) in (8, 11):
            bad += 1; continue
        if any(min(abs(body(j, p)[0] - sun) % 360, 360 - abs(body(j, p)[0] - sun) % 360) < lim for p, lim in (('Jupiter', 11), ('Venus', 10))):
            bad += 1
    return bad * 2 > n


def muhurta_months(cc, D, C, now, horizon=18):
    """Favourable months ahead for marriage, property and business. Not a full muhurta election."""
    from .report_v7 import transit_signs, functional
    themes = {
        'marriage': [7],
        'property': [4],
        'business': [10, 11],
    }
    out = {k: [] for k in themes}
    start = dt.datetime(now.year, now.month, 1)
    for i in range(horizon):
        m0 = start + dt.timedelta(days=32 * i)
        m0 = dt.datetime(m0.year, m0.month, 1)
        if m0.month == 12:
            m1 = dt.datetime(m0.year + 1, 1, 1)
        else:
            m1 = dt.datetime(m0.year, m0.month + 1, 1)
        mid = m0 + (m1 - m0) / 2
        md, ad, pd = D.at(mid)
        J, S = transit_signs(mid)
        no_wedding = _no_wedding_month(m0, m1)
        for theme, houses in themes.items():
            if theme == 'marriage' and no_wedding:
                continue
            hs = [(cc.lagna + h - 1) % 12 for h in houses]
            lords = [LORD[s] for s in hs]
            dasha_hit = ad in lords or md in lords or pd in lords
            ch = chara_ok(cc, C, theme, mid, houses)
            ju = any((J - s) % 12 in (0, 4, 8) for s in hs)
            if (dasha_hit and ju) or (dasha_hit and ch) or (ju and ch and dasha_hit):
                conf = 'medium' if (dasha_hit and ju and ch) else 'low'
                out[theme].append(dict(start=m0, end=m1, conf=conf, dasha=(md, ad, pd)))
    # keep at most 5 per theme, skip adjacent duplicates already by month
    for k in out:
        out[k] = out[k][:5]
    return out


def remedies(cc, D, now, ylord=None):
    """Three optional, non-medical suggestions tied to the current dasha / year lord. Each uses a DIFFERENT planet
    (earlier the sub-period lord and the year lord were often the same, so one practice was printed twice)."""
    md, ad, pd = D.at(now)
    used = set()
    def pick(*cands):
        for p in cands:
            if p and p not in used:
                used.add(p); return p
        return 'Jupiter'
    mal = next((p for p in (md, ad) if p in ('Saturn', 'Rahu', 'Mars', 'Ketu')), None)
    tips = [('timing', pick(ad, md, LORD[cc.lagna])),
            ('charity', pick(mal, md, 'Jupiter', 'Venus')),
            ('remember', pick(ylord, LORD[cc.lagna], 'Venus', 'Sun', 'Mercury', 'Saturn', 'Mars'))]
    return tips[:3]


# ------------------------------------------------------------------ ICS
def ics_escape(s):
    return (s or '').replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')


def to_ics(windows, muhurta, name, now):
    def dstr(t):
        return t.strftime('%Y%m%d')
    lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//kundali.lifebook//Life timeline//EN', 'CALSCALE:GREGORIAN',
             'X-WR-CALNAME:' + ics_escape(f'kundali.lifebook · {name}')]
    uid = 0
    def ev(start, end, summary, desc, conf=''):
        nonlocal uid
        uid += 1
        # all-day, end exclusive
        e = end + dt.timedelta(days=1)
        lines.extend([
            'BEGIN:VEVENT',
            f'UID:v7-{uid}-{start.strftime("%Y%m%d")}@kundali.lifebook',
            f'DTSTAMP:{now.strftime("%Y%m%dT%H%M%SZ")}',
            f'DTSTART;VALUE=DATE:{dstr(start)}',
            f'DTEND;VALUE=DATE:{dstr(e)}',
            'SUMMARY:' + ics_escape(summary),
            'DESCRIPTION:' + ics_escape(desc),
            'END:VEVENT',
        ])
    for w in windows:
        if w.get('past'):
            continue
        label = w.get('label_en') or w.get('kind') or 'Window'
        ev(w['start'], w['end'], f'{label} ({w.get("conf","?")})',
           'Rule-based estimate from the life timeline. Not a certainty; for entertainment only.')
    if muhurta:
        names = {'marriage': 'Favourable month for marriage plans',
                 'property': 'Favourable month for property plans',
                 'business': 'Favourable month for business plans'}
        for k, rows in muhurta.items():
            for r in rows:
                ev(r['start'], r['end'] - dt.timedelta(days=1), f'{names[k]}',
                   'A favourable month to start looking, not an election of a single date. Rule-based, not a certainty.')
    lines.append('END:VCALENDAR')
    return '\r\n'.join(lines) + '\r\n'


# ------------------------------------------------------------------ feedback store (token-keyed, no birth details)
def _fb_key(tok):
    """Old key: the whole unlock header, which changed whenever a token was added. Read only, for ticks saved before."""
    import pay
    return 'kv3/v7fb/' + hmac.new(pay._secret(), b'v7fb|' + tok.encode(), hashlib.sha256).hexdigest()[:32]


def _fb_key2(bh):
    """Legacy shared-chart key; retained only for cleanup/testing, never read by the current feedback store."""
    import pay
    return 'kv3/v7fb2/' + hmac.new(pay._secret(), b'v7fb2|' + str(bh).encode(), hashlib.sha256).hexdigest()[:32]


def _fb_entitlement_key(pid, bh):
    """Current feedback key: verified paid entitlement AND chart. No raw token/payment ID in the object path."""
    import pay
    if not isinstance(pid, str) or not 0 < len(pid) <= 128 or pid.startswith("free_") or not isinstance(bh, str) or not bh:
        return None
    material = json.dumps([pid, bh], separators=(",", ":")).encode()
    return 'kv3/v7fb2/entitlement/' + hmac.new(pay._secret(), b'v7fb-entitlement-v1|' + material, hashlib.sha256).hexdigest()[:32]


def _fb_read(st, pid, bh):
    key = _fb_entitlement_key(pid, bh)
    raw = st.get(key) if key else None
    if raw:
        import upi
        try:
            j = json.loads(raw)
            if time.time() - int(j.get("ts", 0)) >= upi.FEEDBACK_TTL:
                return None
            if not hmac.compare_digest(str(j.get("h", "")), bh):
                return None
        except (ValueError, TypeError, AttributeError):
            return None
    return raw


def save_feedback(pid, bh, matches, failed=None):
    import upi
    key = _fb_entitlement_key(pid, bh)
    if not key:
        return False
    st = upi.store()
    if not st:
        return False
    if not matches and not failed:
        items = [b for b in st.list(key) if b['pathname'] == key]
        if items:
            st.delete(items)
        return True
    body = json.dumps({'h': bh, 'matches': (matches or [])[:20], 'failed': (failed or [])[:20], 'ts': int(time.time())}, ensure_ascii=False).encode()
    return st.put(key, body, 'application/json', overwrite=True)


def _load_entitlement_feedback(pid, bh, field):
    import upi
    if not _fb_entitlement_key(pid, bh):
        return []
    st = upi.store()
    if not st:
        return []
    raw = _fb_read(st, pid, bh)
    if not raw:
        return []
    try:
        j = json.loads(raw)
        return list(j.get(field) or [])[:20]
    except (ValueError, TypeError, AttributeError):
        _skipped()
        return []


def load_feedback(pid, bh):
    return _load_entitlement_feedback(pid, bh, "matches")


def load_failed(pid, bh):
    return _load_entitlement_feedback(pid, bh, "failed")
