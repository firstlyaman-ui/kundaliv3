"""detail full format: independent Ashtakavarga and partial Shadbala checks.
Bindu tables are the standard ones (houses counted from each contributor). The result is compared with the second
implementation already computed per request (the second per-request calculation); a section is marked verified only when both agree."""
from ..engine import PL, EXALT
P7 = PL[:7]
# contributor order: Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Lagna
BAV = {
 'Sun':     [(1,2,4,7,8,9,10,11),(3,6,10,11),(1,2,4,7,8,9,10,11),(3,5,6,9,10,11,12),(5,6,9,11),(6,7,12),(1,2,4,7,8,9,10,11),(3,4,6,10,11,12)],
 'Moon':    [(3,6,7,8,10,11),(1,3,6,7,10,11),(2,3,5,6,9,10,11),(1,3,4,5,7,8,10,11),(1,4,7,8,10,11,12),(3,4,5,7,9,10,11),(3,5,6,11),(3,6,10,11)],
 'Mars':    [(3,5,6,10,11),(3,6,11),(1,2,4,7,8,10,11),(3,5,6,11),(6,10,11,12),(6,8,11,12),(1,4,7,8,9,10,11),(1,3,6,10,11)],
 'Mercury': [(5,6,9,11,12),(2,4,6,8,10,11),(1,2,4,7,8,9,10,11),(1,3,5,6,9,10,11,12),(6,8,11,12),(1,2,3,4,5,8,9,11),(1,2,4,7,8,9,10,11),(1,2,4,6,8,10,11)],
 'Jupiter': [(1,2,3,4,7,8,9,10,11),(2,5,7,9,11),(1,2,4,7,8,10,11),(1,2,4,5,6,9,10,11),(1,2,3,4,7,8,10,11),(2,5,6,9,10,11),(3,5,6,12),(1,2,4,5,6,7,9,10,11)],
 'Venus':   [(8,11,12),(1,2,3,4,5,8,9,11,12),(3,5,6,9,11,12),(3,5,6,9,11),(5,8,9,10,11),(1,2,3,4,5,8,9,10,11),(3,4,5,8,9,10,11),(1,2,3,4,5,8,9,11)],
 'Saturn':  [(1,2,4,7,8,10,11),(3,6,11),(3,5,6,10,11,12),(6,8,9,10,11,12),(5,6,11,12),(6,11,12),(3,5,6,11),(1,3,4,6,10,11)],
}
# Variant A (the tradition that the second implementation follows) differs from the table above in three points only:
# Moon: 9th from the Moon (A) instead of 9th from Mars; 2nd from Jupiter (A) instead of 12th; Venus: 4th from Mars (A) instead of 5th.
BAV_A = {k: list(v) for k, v in BAV.items()}
BAV_A['Moon'] = [(3,6,7,8,10,11),(1,3,6,7,9,10,11),(2,3,5,6,10,11),(1,3,4,5,7,8,10,11),(1,2,4,7,8,10,11),(3,4,5,7,9,10,11),(3,5,6,11),(3,6,10,11)]
BAV_A['Venus'] = [(8,11,12),(1,2,3,4,5,8,9,11,12),(3,4,6,9,11,12),(3,5,6,9,11),(5,8,9,10,11),(1,2,3,4,5,8,9,10,11),(3,4,5,8,9,10,11),(1,2,3,4,5,8,9,11)]
TOTALS = dict(Sun=48, Moon=49, Mars=39, Mercury=54, Jupiter=56, Venus=52, Saturn=39)

def ashtakavarga(c, table=None):
    """-> (bav {planet: [12 sign counts, Aries first]}, sav [12]). table: BAV_A (default) or BAV (variant B)."""
    table = table or BAV_A
    src = [c.sign(p) for p in P7] + [c.lagna]
    bav = {}
    for p in P7:
        row = [0] * 12
        for k, houses in enumerate(table[p]):
            for h in houses: row[(src[k] + h - 1) % 12] += 1
        bav[p] = row
    sav = [sum(bav[p][s] for p in P7) for s in range(12)]
    return bav, sav

def check_av(c, pj):
    """Compare with the second implementation. -> dict(ok, rows_ok, totals_ok, sav_total)"""
    bav, sav = ashtakavarga(c, BAV_A); bav_b, sav_b = ashtakavarga(c, BAV)
    other = pj.get('bav') or []
    rows_ok = {p: (i < len(other) and list(other[i]) == bav[p]) for i, p in enumerate(P7)}
    totals_ok = all(sum(bav[p]) == TOTALS[p] for p in P7)
    sav_ok = list(pj.get('sav') or []) == sav
    return dict(ok=all(rows_ok.values()) and totals_ok and sav_ok and sum(sav) == 337, rows_ok=rows_ok, totals_ok=totals_ok, sav_ok=sav_ok, bav=bav, sav=sav, bav_b=bav_b, sav_b=sav_b)

# ---- Shadbala: components recomputed independently where the formula is simple and unambiguous
NAIS = dict(Sun=60.0, Moon=51.43, Mars=17.14, Mercury=25.71, Jupiter=34.29, Venus=42.86, Saturn=8.57)
DEEP_DEBIL = dict(Sun=190.0, Moon=213.0, Mars=118.0, Mercury=345.0, Jupiter=275.0, Venus=177.0, Saturn=20.0)
def _arc(a, b): return abs((a - b + 180) % 360 - 180)
def uchcha(c, p): return _arc(c.pos[p], DEEP_DEBIL[p]) / 3.0
def dig(c, p):
    """Directional strength: 60 virupas at the strong point, 0 at the opposite point (strong points: Asc for Mercury/Jupiter,
    nadir for Moon/Venus, descendant for Saturn, midheaven for Sun/Mars)."""
    asc, mc = c.asc, c.mc
    strong = {'Mercury': asc, 'Jupiter': asc, 'Moon': (mc + 180) % 360, 'Venus': (mc + 180) % 360,
              'Saturn': (asc + 180) % 360, 'Sun': mc, 'Mars': mc}[p]
    return (180 - _arc(c.pos[p], strong)) / 3.0
# required totals in rupas: two works agree for six planets; for Jupiter one gives 6.5, the other 8.5
REQ = dict(Sun=6.5, Moon=6.0, Mars=5.0, Mercury=7.0, Jupiter=6.5, Venus=5.5, Saturn=5.0)
REQ_ALT = dict(Jupiter=8.5)

def check_sb(c, pj):
    """-> dict(naisargika_ok, dig_ok, mine{...}, other{...}). Tolerance: 1.5 virupas (cusp conventions differ slightly)."""
    sb = pj.get('shadbala') or {}
    mine_n = [NAIS[p] for p in P7]; mine_d = [dig(c, p) for p in P7]
    oth_n = sb.get('naisargika') or []; oth_d = sb.get('dig') or []
    n_ok = len(oth_n) == 7 and all(abs(a - b) <= 0.05 for a, b in zip(mine_n, oth_n))
    d_diff = [abs(a - b) for a, b in zip(mine_d, oth_d)] if len(oth_d) == 7 else [99] * 7
    d_ok = all(x <= 1.5 for x in d_diff)
    return dict(naisargika_ok=n_ok, dig_ok=d_ok, dig_diff=max(d_diff), mine_dig=mine_d, uchcha=[uchcha(c, p) for p in P7])
