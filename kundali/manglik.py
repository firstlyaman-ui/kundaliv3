"""One Manglik (Mangal dosha) rule for every product (V6, detail, plain, V7, Life Book, matching).

Before this module, V6 (analysis.Facts.manglik) and V7 (v7.tech.mangal_dosha) used different houses and
different cancellations, so one person could be told two different things.

Rule used here (stated in the reports):
* Mars is checked from the Lagna, the Moon and Venus.
* Houses 1, 4, 7, 8 and 12 give the dosha; the 2nd house (counted mainly in South India) gives a milder form.
* Cancellations (parihara), each recorded by name:
    - own_or_exalt: Mars in Aries or Scorpio (own) or Capricorn (exalted);
    - house_sign:   the classical house-and-sign exemptions, judged for each reference point separately:
                    2nd in Gemini/Virgo, 4th in Aries/Scorpio, 7th in Cancer/Capricorn,
                    8th in Sagittarius/Pisces, 12th in Taurus/Libra;
    - jupiter:      Jupiter conjunct Mars or aspecting it (5th, 7th, 9th sign aspect);
    - moon:         Moon conjunct Mars (Chandra-Mangal);
    - lagna:        Cancer or Leo lagna (Mars is a yogakaraka or a functional benefic there).
* Strength: none / mild (2nd house only) / full / partial (some cancellation) /
  cancelled (every reference point that shows the dosha is covered by a cancellation).
* In matching, the dosha is treated as balanced when both partners have it (see v7.tech.match_pair).
"""
FULL = (1, 4, 7, 8, 12)
MILD = (2,)
HOUSE_SIGN = {2: (2, 5), 4: (0, 7), 7: (3, 9), 8: (8, 11), 12: (1, 6)}
REFS = ('lagna', 'moon', 'venus')


def _h(mars_sign, ref_sign):
    return (mars_sign - ref_sign) % 12 + 1


def assess(c):
    """c: an engine.Chart (needs .sign(), .lagna)."""
    ms = c.sign('Mars')
    ref_sign = {'lagna': c.lagna, 'moon': c.sign('Moon'), 'venus': c.sign('Venus')}
    h = {r: _h(ms, ref_sign[r]) for r in REFS}
    full = {r: h[r] in FULL for r in REFS}
    mild = {r: h[r] in MILD for r in REFS}

    glob = []
    if ms in (0, 7, 9):
        glob.append('own_or_exalt')
    js = c.sign('Jupiter')
    if js == ms:
        glob.append('jupiter')
    elif (ms - js) % 12 + 1 in (5, 7, 9):
        glob.append('jupiter')
    if c.sign('Moon') == ms:
        glob.append('moon')
    if c.lagna in (3, 4):
        glob.append('lagna')
    per_ref = {r: [] for r in REFS}
    for r in REFS:
        if ms in HOUSE_SIGN.get(h[r], ()):
            per_ref[r].append('house_sign')

    flagged = [r for r in REFS if full[r] or mild[r]]
    cancels = list(glob)
    for r in flagged:
        for x in per_ref[r]:
            if x not in cancels:
                cancels.append(x)
    covered = [r for r in flagged if glob or per_ref[r]]
    any_full = any(full.values())
    if not flagged:
        strength = 'none'
    elif flagged and len(covered) == len(flagged):
        strength = 'cancelled'
    elif cancels:
        strength = 'partial'
    elif any_full:
        strength = 'full'
    else:
        strength = 'mild'
    present = bool(flagged)
    return dict(
        # shared
        present=present, strength=strength, cancels=cancels, cancels_by_ref=per_ref, rule='lagna_moon_venus_1_2_4_7_8_12',
        # engine.Chart.manglik() keys
        from_lagna=h['lagna'], from_moon=h['moon'], from_venus=h['venus'],
        lagna=full['lagna'] or mild['lagna'], moon=full['moon'] or mild['moon'], venus=full['venus'] or mild['venus'],
        # V6 keys
        canc=cancels, lag=full['lagna'] or mild['lagna'], moon_=full['moon'] or mild['moon'],
        venus_=full['venus'] or mild['venus'],
        # V7 keys
        h_lagna=h['lagna'], h_moon=h['moon'], h_venus=h['venus'],
        flags={'lagna': full['lagna'], 'moon': full['moon'], 'venus': full['venus'],
               'lagna_mild': mild['lagna'], 'moon_mild': mild['moon'], 'venus_mild': mild['venus']},
        mild_only=present and not any_full,
    )


def label(m, lang='en'):
    """Short, consistent verdict wording for every report."""
    en = {'none': 'no', 'mild': 'mild (2nd house only)', 'full': 'yes',
          'partial': 'partial (some classical cancellation)', 'cancelled': 'cancelled by classical exceptions'}
    hi = {'none': 'नहीं', 'mild': 'हल्का (केवल द्वितीय भाव)', 'full': 'हाँ',
          'partial': 'आंशिक (कुछ शास्त्रीय परिहार)', 'cancelled': 'शास्त्रीय परिहार से निरस्त'}
    return (hi if lang == 'hi' else en)[m['strength']]
