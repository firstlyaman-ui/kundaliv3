"""Readings of the divisional (D-) charts, shared by the complete report (v6) and the Life Book (v7).

Two kinds of evidence are used, and kept apart on purpose:
  * planet-based: how the lord of the topic house (counted in D1) and the natural significator sit in
    the varga, by the standard dignity tables. Planets move slowly, so these barely change with a few
    minutes of birth-time error (the Moon is left out of the finer vargas when the time is not confirmed).
  * ascendant-based: the varga's own ascendant, where its lord sits, and the topic house inside the varga.
    The varga ascendant moves fast (D9 about every 13 minutes, D60 every 2), so these are used only when the
    birth time is stated as from a record.
D2 (Hora) is read the classical way: benefics in the Moon's hora and malefics in the Sun's hora.
"""
from .engine import PL, LORD, PL_HI, SIGNS_HI, DIG_HI
from .lex import SIGN_EN, DIG_EN, LORDN_HI, LORDN_EN

SCORE = {'exalted': 2, 'moolatrikona': 2, 'own': 1.5, 'great friend': 1, 'friend': .5,
         'neutral': 0, 'enemy': -.5, 'great enemy': -1, 'debilitated': -2}
BENEFIC = ('Jupiter', 'Venus', 'Mercury', 'Moon')
MALEFIC = ('Sun', 'Mars', 'Saturn')

# n, Hindi name, English name, area (hi, en), topic houses (from D1 lagna and inside the varga), significators
VARGAS = [
    (3, 'द्रेष्काण', 'Drekkana', ('भाई-बहन, साहस और अपने प्रयास', 'siblings, courage and your own efforts'), (3,), ('Mars',)),
    (4, 'चतुर्थांश', 'Chaturthamsa', ('घर, ज़मीन-संपत्ति और स्थिर सुख', 'home, property and settled comfort'), (4,), ('Mars', 'Venus')),
    (7, 'सप्तांश', 'Saptamsa', ('संतान और रचनात्मकता', 'children and creativity'), (5,), ('Jupiter',)),
    (9, 'नवांश', 'Navamsa', ('विवाह, साझेदारी और ग्रहों का भीतरी बल', 'marriage, partnership and the inner strength of the planets'), (7,), None),
    (10, 'दशमांश', 'Dashamsa', ('करियर, पद और काम', 'career, status and work'), (10,), ('Sun', 'Saturn')),
    (12, 'द्वादशांश', 'Dwadasamsa', ('माता-पिता और कुल-परंपरा', 'parents and family line'), (4, 9), ('Sun', 'Moon')),
    (16, 'षोडशांश', 'Shodasamsa', ('वाहन, सुख-सुविधा और रोज़ की प्रसन्नता', 'vehicles, comforts and everyday happiness'), (4,), ('Venus',)),
    (20, 'विंशांश', 'Vimsamsa', ('उपासना, साधना और आस्था', 'spiritual practice and faith'), (5, 9), ('Jupiter',)),
    (24, 'चतुर्विंशांश', 'Chaturvimsamsa', ('शिक्षा, विद्या और ज्ञान', 'education, learning and knowledge'), (4, 5), ('Mercury', 'Jupiter')),
    (27, 'भांश', 'Bhamsa', ('सामान्य बल और सहनशक्ति', 'general strength and stamina'), (1,), ('Sun', 'Mars')),
    (30, 'त्रिंशांश', 'Trimsamsa', ('कठिनाइयाँ, स्वास्थ्य के कमज़ोर बिंदु और बाधाओं का सामना', 'setbacks, health weak points and how you meet them'), (1, 6), ('Saturn',)),
    (40, 'खवेदांश', 'Khavedamsa', ('मातृ-पक्ष से मिले शुभ-अशुभ प्रभाव', 'what comes down the mother’s side'), (4,), ('Moon',)),
    (45, 'अक्षवेदांश', 'Akshavedamsa', ('पितृ-पक्ष से मिले प्रभाव और चरित्र', 'what comes down the father’s side, and character'), (9,), ('Sun',)),
    (60, 'षष्ट्यंश', 'Shashtiamsa', ('पूर्व कर्म और पूरी कुंडली का सार', 'past karma and the chart as a whole'), (1,), None),
]


def _lord(lagna, h): return LORD[(lagna + h - 1) % 12]


def _verdict(score):
    if score >= 1: return ('मज़बूत सहारा: इस क्षेत्र के कारक ग्रह यहाँ बलवान हैं।', 'Strong support: the planets that govern this area are well placed here.')
    if score >= .3: return ('अच्छा सहारा: फल सामान्य से अच्छे रहते हैं।', 'Good support: results tend to be better than average.')
    if score > -.5: return ('मिला-जुला: फल स्थिर प्रयास से मिलते हैं।', 'Mixed: results come with steady effort.')
    return ('ध्यान चाहिए: धैर्य और सोच-समझकर किया प्रयास काम आता है; कठिनाई टिकाऊ नहीं, सुधरने वाली है।',
            'Needs care: patience and deliberate effort pay off; the difficulty is workable, not fixed.')


def varga_readings(c, T, sure, gender='M', table=None, P=None):
    """HTML: one row per varga (chart, area, what was checked, reading) plus a short D9 note.
    T(hi, en) is the report's label function, P(hi, en) its paragraph function (T if None),
    table(head, rows) its table helper (a plain one if None). Hindi and English are built in parallel
    because bilingual T/P return markup that must not be cut."""
    P = P or T
    if table is None:
        def table(head, rows):
            return ('<table class="d"><thead><tr>' + ''.join(f'<th>{x}</th>' for x in head) + '</tr></thead><tbody>'
                    + ''.join('<tr>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>' for r in rows) + '</tbody></table>')
    rows = []

    # ---- D2 Hora: Sun's hora = Leo (4), Moon's hora = Cancer (3)
    good = [p for p in PL[:7] if (c.varga(p, 2) == 3) == (p in BENEFIC)]
    ns = sum(1 for p in PL[:7] if c.varga(p, 2) == 4)
    vh, ve = _verdict((len(good) - 3.5) / 2)
    if ns >= 4: sh, se = 'धन मुख्य रूप से अपनी पहल, पद और सक्रिय कमाई से आता है।', 'Money comes mainly through your own initiative, position and active earning.'
    else: sh, se = 'धन मुख्य रूप से धीरे-धीरे जमा करने, परिवार, व्यापार और संबंधों से बनता है।', 'Money builds mainly through steady saving, family, trade and relationships.'
    rows.append(['D2 · ' + T('होरा', 'Hora'), T('धन और उसे कमाने का ढंग', 'wealth and how it is earned'),
                 T(f'सूर्य की होरा में {ns}, चंद्र की होरा में {7 - ns} ग्रह; अनुकूल होरा में {len(good)}/7',
                   f'{ns} planets in the Sun’s hora, {7 - ns} in the Moon’s; {len(good)} of 7 in their favourable hora'),
                 P(f'{vh} {sh}', f'{ve} {se}')])

    for n, nh, ne, (ah, ae), houses, kars in VARGAS:
        if n == 60 and not sure: continue
        if n == 9: kars = ('Venus',) if gender == 'M' else ('Jupiter',)
        elif kars is None: kars = tuple(PL[:7])
        facts = []   # (score, weight, planet, hindi, english)
        seen = set()
        def add(p, lh, le, w=1.0):
            if p in seen or (p == 'Moon' and not sure and n >= 12): return
            seen.add(p); d = c.varga_dignity(p, n)
            facts.append((SCORE.get(d, 0), w, p, f'{lh}{PL_HI.get(p, p)}: {DIG_HI.get(d, d)}', f'{le}{p}: {DIG_EN.get(d, d)}'))
        for h in houses: add(_lord(c.lagna, h), LORDN_HI[h - 1] + ' ', f'D1 {LORDN_EN[h - 1]} ')
        if n == 9: add(_lord(c.lagna, 1), LORDN_HI[0] + ' ', f'D1 {LORDN_EN[0]} ')
        for p in kars: add(p, '', '', w=(.5 if n == 60 else 1.0))
        scores = [s_ * w for s_, w, *_ in facts]; weights = [w for _, w, *_ in facts]
        xh, xe = '', ''
        if sure:
            va = c.varga('Asc', n); vl = LORD[va]
            hl = (c.varga(vl, n) - va) % 12 + 1
            scores.append((1 if hl in (1, 4, 5, 7, 9, 10) else (-1 if hl in (6, 8, 12) else 0)) + SCORE.get(c.varga_dignity(vl, n), 0) / 2); weights.append(1)
            xh = f' · D{n} लग्न {SIGNS_HI[va]}, स्वामी {PL_HI[vl]} {hl}वें भाव में'; xe = f' · D{n} Asc {SIGN_EN[va]}, its lord {vl} in house {hl}'
            th = houses[0]; ts = (va + th - 1) % 12
            occ = [p for p in PL if c.varga(p, n) == ts]
            if occ:
                scores.append(sum(.5 if p in BENEFIC else (-.5 if SCORE.get(c.varga_dignity(p, n), 0) < 1.5 else 0) for p in occ)); weights.append(1)
                xh += f'; {th}वें भाव में ' + ', '.join(PL_HI[p] for p in occ); xe += f'; in its house {th}: ' + ', '.join(occ)
        if not weights: continue
        score = sum(scores) / sum(weights)
        vh, ve = _verdict(score)
        best = max(facts, key=lambda f: f[0]); worst = min(facts, key=lambda f: f[0])
        if best[0] >= 1.5:
            vh += f' सबसे बड़ा सहारा: {PL_HI[best[2]]}।'; ve += f' Main helper: {best[2]}.'
        if worst[0] <= -1:
            vh += f' {PL_HI[worst[2]]} की दशा-अंतर्दशा में यहाँ अधिक सावधानी रखें।'; ve += f' Take extra care here during {worst[2]} periods.'
        rows.append([f'D{n} · ' + T(nh, ne), T(ah, ae),
                     T(' · '.join(f[3] for f in facts) + xh, ' · '.join(f[4] for f in facts) + xe), P(vh, ve)])

    out = table([T('वर्ग', 'Chart'), T('जीवन-क्षेत्र', 'Life area'), T('क्या देखा', 'What was checked'), T('फल', 'Reading')], rows)

    # ---- D9 note: vargottama planets, and dignity that changes between D1 and D9
    vgo = [p for p in PL if c.varga(p, 9) == c.sign(p) and (sure or p != 'Moon')]
    up = [p for p in PL[:7] if SCORE.get(c.dignity(p), 0) <= -1 and SCORE.get(c.varga_dignity(p, 9), 0) >= 1.5]
    down = [p for p in PL[:7] if SCORE.get(c.dignity(p), 0) >= 1.5 and SCORE.get(c.varga_dignity(p, 9), 0) <= -1]
    nh, ne = [], []
    hi_ = lambda xs: ', '.join(PL_HI[p] for p in xs)
    if vgo: nh.append(f'वर्गोत्तम (D1 और D9 में एक ही राशि, इसलिए अधिक भरोसेमंद फल): {hi_(vgo)}।'); ne.append(f'Vargottama (same sign in D1 and D9, so their results are steadier): {", ".join(vgo)}.')
    if up: nh.append(f'D1 में कमज़ोर पर D9 में बलवान, इसलिए समय के साथ सुधरते हैं: {hi_(up)}।'); ne.append(f'Weak in D1 but strong in D9, so they improve with time: {", ".join(up)}.')
    if down: nh.append(f'D1 में बलवान पर D9 में कमज़ोर, इसलिए इनका वादा दिखने से कम पूरा होता है: {hi_(down)}।'); ne.append(f'Strong in D1 but weak in D9, so they deliver less than they seem to promise: {", ".join(down)}.')
    if nh: out += '<p>' + P(' '.join(nh), ' '.join(ne)) + '</p>'
    if sure:
        out += '<div class="note">' + P('जन्म-समय रिकॉर्ड से बताया गया है, इसलिए हर वर्ग का अपना लग्न भी पढ़ा गया है।',
                                        'The birth time is stated as from a record, so each chart’s own ascendant is read as well.') + '</div>'
    else:
        out += '<div class="note">' + P('जन्म-समय की पुष्टि नहीं, इसलिए ये फल केवल ग्रहों की स्थिति से हैं (कुछ मिनट की भूल से ये लगभग नहीं बदलते); वर्गों के अपने लग्न और D60 छोड़े गए, और बारीक वर्गों में चंद्रमा भी।',
                                        'The birth time is not confirmed, so these readings use planet positions only (a few minutes of error hardly changes them); the charts’ own ascendants and D60 are left out, and so is the Moon in the finer charts.') + '</div>'
    return out
