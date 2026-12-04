"""Gemstone suitability for the detail report (optional, traditional belief only).

Pure chart logic; there is no shop, product, price or link data anywhere in this module.
Only rules that passed the two-work gate are used (see kb_detail.json, cat 'gems'). Where the works
disagree, the planet is put under 'views' and NO stone is recommended for it."""
from ..engine import NF

P7 = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']
GEM = {'Sun': ('माणिक्य (रूबी)', 'Ruby'), 'Moon': ('मोती', 'Pearl'), 'Mars': ('मूँगा', 'Red coral'),
       'Mercury': ('पन्ना', 'Emerald'), 'Jupiter': ('पुखराज', 'Yellow sapphire'), 'Venus': ('हीरा', 'Diamond'),
       'Saturn': ('नीलम', 'Blue sapphire'), 'Rahu': ('गोमेद', 'Hessonite'), 'Ketu': ('लहसुनिया', 'Cat’s eye')}
SURA = {'Sun', 'Moon', 'Mars', 'Jupiter'}
SAME_HAND_OK = {frozenset(x) for x in (('Sun', 'Venus'), ('Sun', 'Mercury'), ('Moon', 'Mercury'), ('Jupiter', 'Mercury'))}


def enemy(a, b):
    return b in NF[a][1] or a in NF[b][1]


def plan(lord, dig, combust):
    """lord(h) -> planet ruling house h; dig(p) -> dignity word; combust(p) -> bool.
    Returns dict with lists:
      rec   [(planet, roles, houses)]   passes every gated rule
      views [(planet, reason, houses)]  works disagree -> both views shown, nothing recommended
      avoid [(planet, reason, houses)]  gated 'avoid' rule applies
      none  [(planet, '', houses)]      no rule points either way
      clash [(a, b)]                    recommended stones the traditions say not to combine"""
    LL = lord(1)
    res = dict(rec=[], views=[], avoid=[], none=[], clash=[])
    for p in P7:
        o = [h for h in range(1, 13) if lord(h) == p]
        tri = [h for h in o if h in (5, 9)]
        ken = [h for h in o if h in (4, 7, 10)]
        bad = [h for h in o if h in (6, 8, 12)]
        roles = (['lagna'] if p == LL else []) + (['trikona'] if tri else []) + (['yogakaraka'] if tri and ken else [])
        if not roles:
            if bad: res['avoid'].append((p, 'dusthana', o))
            elif any(h in (3, 11) for h in o): res['avoid'].append((p, '3_11', o))
            else: res['none'].append((p, '', o))
            continue
        if p != LL and bad: res['views'].append((p, 'mixed', o)); continue
        if p != LL and enemy(p, LL): res['views'].append((p, 'enemy', o)); continue
        if dig(p) == 'debilitated': res['views'].append((p, 'debilitated', o)); continue
        if p != 'Sun' and combust(p): res['views'].append((p, 'combust', o)); continue
        res['rec'].append((p, roles, o))
    rp = [x[0] for x in res['rec']]
    for i, a in enumerate(rp):
        for b in rp[i + 1:]:
            if enemy(a, b) and ((a in SURA) != (b in SURA)) and frozenset((a, b)) not in SAME_HAND_OK:
                res['clash'].append((a, b))
    return res
