"""Neecha bhanga (cancellation of debility): one shared rule for every report.

Classical conditions, as commonly taught:
  disp_kendra    the lord of the debilitation sign is in a kendra from the lagna or the Moon
  exlord_kendra  the lord of the planet's exaltation sign is in a kendra from the lagna or the Moon
  exalter_kendra the planet that is exalted in this sign is in a kendra from the lagna or the Moon
  disp_aspect    the lord of the debilitation sign joins or aspects the debilitated planet
  mutual_kendra  the debilitation-sign lord and the exaltation-sign lord are in kendras from each other
  nav_exalt      the debilitated planet is exalted in the navamsa
A debilitated planet merely sitting in a kendra itself is not counted.
"""
from .engine import PL, LORD, EXALT, DEBIL

KENDRA = (1, 4, 7, 10)
SEVEN = ('Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn')
ASPECT = dict(Mars=(4, 7, 8), Jupiter=(5, 7, 9), Saturn=(3, 7, 10))


def _from(a_sign, b_sign):
    return (b_sign - a_sign) % 12 + 1


def _kendra_lagna_or_moon(c, q):
    return c.house(q) in KENDRA or _from(c.sign('Moon'), c.sign(q)) in KENDRA


def _sees(c, q, p):
    """q joins p or casts a full graha drishti on p's sign."""
    d = _from(c.sign(q), c.sign(p))
    return d == 1 or d in ASPECT.get(q, (7,))


def assess(c):
    """{planet: [(reason, by_planet), ...]} for every debilitated planet with at least one condition."""
    out = {}
    for p in SEVEN:
        ds = c.sign(p)
        if ds != DEBIL[p]:
            continue
        disp = LORD[ds]
        exlord = LORD[EXALT[p]]
        exalters = [q for q in SEVEN if EXALT[q] == ds and q != p]
        why = []
        if disp != p and _kendra_lagna_or_moon(c, disp):
            why.append(('disp_kendra', disp))
        if exlord != p and _kendra_lagna_or_moon(c, exlord):
            why.append(('exlord_kendra', exlord))
        for q in exalters:
            if _kendra_lagna_or_moon(c, q):
                why.append(('exalter_kendra', q))
        if disp != p and _sees(c, disp, p):
            why.append(('disp_aspect', disp))
        if disp != exlord and _from(c.sign(disp), c.sign(exlord)) in KENDRA:
            why.append(('mutual_kendra', disp))
        if c.varga(p, 9) == EXALT[p]:
            why.append(('nav_exalt', p))
        if why:
            out[p] = why
    return out


TEXT = {
    'disp_kendra': ('नीच राशि का स्वामी लग्न या चंद्र से केंद्र में है', 'the lord of its debilitation sign is in a kendra from the lagna or Moon'),
    'exlord_kendra': ('उच्च राशि का स्वामी लग्न या चंद्र से केंद्र में है', 'the lord of its exaltation sign is in a kendra from the lagna or Moon'),
    'exalter_kendra': ('इस राशि में उच्च होने वाला ग्रह लग्न या चंद्र से केंद्र में है', 'the planet exalted in this sign is in a kendra from the lagna or Moon'),
    'disp_aspect': ('नीच राशि का स्वामी इसे देखता या साथ बैठता है', 'the lord of its debilitation sign joins or aspects it'),
    'mutual_kendra': ('नीच एवं उच्च राशि के स्वामी परस्पर केंद्र में हैं', 'the lords of its debilitation and exaltation signs are in kendras from each other'),
    'nav_exalt': ('यह नवांश में उच्च है', 'it is exalted in the navamsa'),
}
