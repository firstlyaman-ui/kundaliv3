"""Public synthetic Jyotish convention and transit boundary regressions.

Astronomical checks are against Swiss functions with explicit flags. Divisional
mappings and dashas are tests of specified traditional rules, not predictions.
No network, customer records, paid reports, or personal inputs.
"""
import datetime as dt
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'vendor')]
import swisseph as swe
from kundali import engine as E
from kundali.v7.tech import calc_context, _periods_in_houses

# traditional source divisional-chart rules: D9 begins from the natal sign (movable), ninth (fixed),
# fifth (dual). D10 from its sign (odd) or ninth (even).
checks = 0
for s in range(12):
    for n in (9, 10):
        first = (s + ([0, 8, 4][s % 3] if n == 9 else 0 if s % 2 == 0 else 8)) % 12
        for q in range(n):
            a = (s * n + q) * 360 / (12 * n)
            b = (s * n + q + 1) * 360 / (12 * n)
            for lon in (a, (a + b) / 2, math.nextafter(b, a)):
                assert E.varga_sign(lon, n) == (first + q) % 12, (n, lon, s, q)
                checks += 1
print(f'PASS {checks} D9/D10 sign-start, interior and adjacent-before-edge checks')

# A fixed-offset local datetime contains fractional seconds. The original
# ingress window truncated end to midnight and omitted start seconds; a real
# Saturn ingress after noon on 2025-03-29 makes that visible.
with calc_context(None):
    c = E.Chart('Fictional fixture', (1990, 1, 1, 12, 0, 0), 5.5, 28.6139, 77.209, '')
    at = dt.datetime(2025, 3, 29, 21, 45, 9)
    start = at - dt.timedelta(minutes=20)
    stop = at + dt.timedelta(minutes=20)
    got = c.ingresses('Saturn', start, stop)
    assert len(got) == 1 and got[0][1:] == (10, 11), got
    crossing = got[0][0]
    assert abs((crossing - at).total_seconds()) < 2, crossing
    for seconds, sign in ((-1, 10), (+1, 11)):
        instant = crossing + dt.timedelta(seconds=seconds)
        jd = swe.julday(instant.year, instant.month, instant.day,
                       instant.hour + instant.minute/60 +
                       (instant.second + instant.microsecond/1e6)/3600 - c.tz)
        raw = swe.calc_ut(jd, swe.SATURN, swe.FLG_SWIEPH | swe.FLG_SIDEREAL)[0][0]
        assert int(raw // 30) == sign, (instant, raw)
        assert abs(c.lon_at('Saturn', instant)[0] - raw) < 1e-9
    # Do not emit a transition outside the requested interval when the sampling
    # step jumps much farther than its end. Empty and reversed intervals are empty.
    before = crossing - dt.timedelta(minutes=1)
    assert not c.ingresses('Saturn', before - dt.timedelta(hours=1), before, step=4)
    assert not c.ingresses('Saturn', before, before)
    assert not c.ingresses('Saturn', crossing, before)
    assert c.ingresses('Saturn', crossing - dt.timedelta(hours=1), crossing + dt.timedelta(hours=1), step=5)[0][1:] == (10,11)
    after = crossing + dt.timedelta(hours=1)
    end = after + dt.timedelta(days=1)
    assert _periods_in_houses(c, 'Saturn', (1,), 11, after, end) == [
        dict(start=after, end=end, sign=11, house=1)]
    assert not _periods_in_houses(c, 'Saturn', (1,), 10, after, end)
    # Every Sade Sati and Dhaiya period is a half-open interval whose midpoint
    # agrees with an independent direct ephemeris query; retrograde returns
    # are distinct, never merged across a non-target sign.
    intervals = _periods_in_houses(c, 'Saturn', (12,1,2,4,8), c.sign('Moon'),
                                   dt.datetime(2020,1,1), dt.datetime(2070,1,1))
    assert intervals
    for row in intervals:
        assert row['start'] < row['end'] and row['house'] in (12,1,2,4,8)
        mid = row['start'] + (row['end'] - row['start']) / 2
        j = E.datetime_jd(mid, c.tz)
        raw = swe.calc_ut(j, swe.SATURN, swe.FLG_SWIEPH|swe.FLG_SIDEREAL)[0][0]
        assert int(raw // 30) == row['sign']
    for a, b in zip(intervals, intervals[1:]):
        assert a['end'] <= b['start'] and (a['end'] != b['start'] or a['sign'] != b['sign'])
    # Cusp visits determined with a finer time-grid agree across 50 years.
    coarse = c.ingresses('Saturn', dt.datetime(2020,1,1), dt.datetime(2070,1,1), step=4)
    fine = c.ingresses('Saturn', dt.datetime(2020,1,1), dt.datetime(2070,1,1), step=.25)
    assert len(coarse) == len(fine)
    assert all(x[1:]==y[1:] and abs((x[0]-y[0]).total_seconds()) < 1
               for x,y in zip(coarse, fine))
    print(f'PASS precise same-day Saturn ingress, clipped intervals, exact Sade Sati/Dhaiya start sign and {len(intervals)} interval midpoint checks; {len(fine)} ingress times agree with quarter-day grid')

    # Independently compute sidereal solar returns with Swiss solcross_ut,
    # not the app's iterative solver. Selected age dates are synthetic.
    for age in (1,5,10,30,60,84):
        j = c._jd_for_years(age, 'truesid')
        direct = swe.solcross_ut(c.pos['Sun'], c.jd + age * 365.256363 - 10,
                                 swe.FLG_SWIEPH | swe.FLG_SIDEREAL)
        assert abs(j-direct)*86400 < .2, (age, j, direct)
    print('PASS six sidereal solar returns against Swiss solcross_ut (<0.2 seconds)')

    # Each chosen dasha convention has its own year duration. Independently
    # partition the 120-year standard nine-lord cycle and verify half-open
    # coverage/order rather than claiming a prediction was correct.
    sequence = ('Ketu','Venus','Sun','Moon','Mars','Rahu','Jupiter','Saturn','Mercury')
    years = dict(zip(sequence,(7,20,6,10,7,18,16,19,17)))
    n, f = E.nak_progress(c.pos['Moon'])
    birth_lord = sequence[n%9]
    order = sequence[n%9:] + sequence[:n%9]
    assert sum(years.values()) == 120
    for mode, duration in (('mean',365.25), ('savana360',360), ('truesid',None)):
        v = c.vimshottari(levels=3,mode=mode)
        lev = {L:sorted((a,b,k) for k,(a,b) in v.items() if len(k)==L)
               for L in (1,2,3)}
        assert [len(lev[L]) for L in (1,2,3)] == [9,81,729]
        assert tuple(k[0] for a,b,k in lev[1]) == order
        assert lev[1][0][0] <= c.local < lev[1][0][1]
        for L in lev:
            assert all(a<b for a,b,_ in lev[L])
            assert all(abs((p[1]-q[0]).total_seconds()) < .001 for p,q in zip(lev[L],lev[L][1:]))
            assert sum(a<=c.local<b for a,b,_ in lev[L]) == 1
        assert abs(c.dasha_balance_years - years[birth_lord]*(1-f)) < 1e-10
        if duration:
            assert abs((lev[1][0][1]-c.local).total_seconds()/86400 -
                       years[birth_lord]*(1-f)*duration)<1e-6
            for a,b,k in lev[1]:
                assert abs((b-a).total_seconds()/86400-years[k[0]]*duration)<1e-6
        for L in (2,3):
            for a,b,path in lev[L]:
                par_a,par_b = v[path[:-1]]
                assert par_a<=a<b<=par_b
    print('PASS 2457 Vimshottari intervals across sidereal, mean365 and savana360 year conventions; counts, ordered partitions, balance and birth occupancy')
