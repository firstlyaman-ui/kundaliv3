"""Synthetic chart authenticity regressions, no private data or payment calls.

This checks civil-time conversion against independently specified UTC instants,
physical planet positions against explicit Swiss Ephemeris flags, ascendant
geometry independently of houses_ex, lunar boundary consistency, true-node
motion, and dasha periods. test_positions_reference.py additionally compares
physical bodies to the independent NASA JPL DE421 ephemeris.
"""
import datetime as dt
import math
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "vendor")]
import app
from kundali import engine as E
from kundali.v7.tech import calc_context, planet_rows
from kundali.v7.report_v7 import Dasha
import swisseph as swe


def delta(a, b):
    return abs((a - b + 180) % 360 - 180)


# Dates/times are fictional, places represented only by public city coordinates.
# Explicit expected UTC is independent of the application's timezone conversion.
cases = [
    ("1990-01-01", "12:00:23", "Asia/Kolkata", None, None, 28.6139, 77.2090,
     "1990-01-01T06:30:23", 5.5),
    ("1944-01-02", "01:02:03", "Asia/Kolkata", None, None, 19.0760, 72.8777,
     "1944-01-01T18:32:03", 6.5),
    ("1940-01-01", "12:00:00", "Asia/Kolkata", None, "calcutta", 22.5726, 88.3639,
     "1940-01-01T06:06:40", 5 + 53/60 + 20/3600),
    ("1990-02-01", "00:03:17", "Asia/Kathmandu", None, None, 27.7172, 85.3240,
     "1990-01-31T18:18:17", 5.75),
    ("2021-11-07", "01:30:59", "America/New_York", 0, None, 40.7128, -74.0060,
     "2021-11-07T05:30:59", -4),
    ("2021-11-07", "01:30:59", "America/New_York", 1, None, 40.7128, -74.0060,
     "2021-11-07T06:30:59", -5),
    ("2000-01-01", "00:02:03", "Australia/Sydney", None, None, -33.8688, 151.2093,
     "1999-12-31T13:02:03", 11),
    ("2000-01-01", "00:00:00", "Pacific/Chatham", None, None, -43.9530, -176.5590,
     "1999-12-31T10:15:00", 13.75),
    ("2024-12-20", "23:59:59", "America/Anchorage", None, None, 61.2181, -149.9003,
     "2024-12-21T08:59:59", -9),
    ("1910-09-01", "23:11:07", "Europe/London", None, None, 51.5074, -0.1278,
     "1910-09-01T23:11:07", 0),
]
positions = 0
worst = {p: 0.0 for p in (*E.PL, 'Asc')}
epoch = dt.datetime(1970, 1, 1)
for date, time, zone, fold, clock, lat, lon, utc, offset in cases:
    person = app.Person(name="Fictional chart", date=date, time=time, lat=lat,
                        lon=lon, tz_name=zone, fold=fold, clock=clock)
    q = app._inp(person)
    assert abs(q['tz'] - offset) < 1e-10, (date, zone, q['tz'], offset)
    utc = dt.datetime.fromisoformat(utc)
    jref = 2440587.5 + (utc - epoch).total_seconds() / 86400
    with calc_context(None):
        c = E.Chart('Fictional', tuple(q[k] for k in ('Y','M','D','h','mi','s')),
                    q['tz'], lat, lon, '', node='mean')
        assert abs(c.jd - jref) * 86400 < 0.0001, (zone, c.jd, jref)

        # Ascendant = intersection of eastern horizon with the obliquity-
        # tilted ecliptic. Determine it geometrically, not via houses_ex.
        theta = math.radians(swe.sidtime(jref) * 15 + lon)
        ob = math.radians(swe.calc_ut(jref, swe.ECL_NUT)[0][0])
        phi = math.radians(lat)
        east = math.degrees(math.atan2(math.cos(theta),
            -math.sin(theta)*math.cos(ob)-math.tan(phi)*math.sin(ob)))
        expected_asc = (east - c.ayan) % 360
        error = delta(expected_asc, c.asc) * 3600
        assert error < 0.01, (zone, c.asc, expected_asc, error)
        worst['Asc'] = max(worst['Asc'], error)

        for p in E.PL:
            pid = E.IDS['Rahu' if p == 'Ketu' else p]
            vals, ret = swe.calc_ut(jref, pid, swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED)
            if p in E.PL[:7]:
                assert ret & swe.FLG_SWIEPH and not ret & swe.FLG_MOSEPH, (p, ret)
            exp = (vals[0] + (180 if p == 'Ketu' else 0)) % 360
            error = delta(c.pos[p], exp) * 3600
            assert error < 0.01, (zone, p, c.pos[p], exp, error)
            worst[p] = max(worst[p], error)
            assert c.house(p) == (int(exp // 30) - int(expected_asc // 30)) % 12 + 1
            assert c.retro(p) == (False if p in ('Sun','Moon') else vals[3] < 0)
            assert c.varga(p, 9) == int(exp * 3 / 10) % 12
            positions += 1
        assert delta(c.pos['Ketu'], c.pos['Rahu'] + 180) < 1e-9
        moon = c.pos['Moon']
        assert E.nak_of(moon) == (int(moon * 3 / 40), int(moon * 3 / 10) % 4 + 1)
        assert E.nak_progress(moon)[0] == E.nak_of(moon)[0]

print(f"PASS {len(cases)} UTC conversions including civil-day crossings, historical clocks, half/quarter offsets and DST folds; {positions} planets/nodes, lagna/D9/whole-sign house geometry")
print("Same-convention reference worst arcsec:", {k: round(v, 6) for k,v in worst.items()})

# Every representable adjacent value just before/on/after each star edge.
for n in range(1, 27):
    edge = n * 360 / 27
    for angle, want in ((math.nextafter(edge, 0), n-1), (edge, n), (math.nextafter(edge, 360), n)):
        k, frac = E.nak_progress(angle)
        assert k == want == E.nak_of(angle)[0], (angle, n, k, want)
        assert 0 <= frac < 1
    assert E.nak_progress(edge)[1] == 0
assert E.nak_progress(0) == E.nak_progress(360) == (0, 0)
print("PASS 78 lunar mansion boundary checks (Vimshottari and Yogini use the same index as the natal nakshatra)")

with calc_context(None):
    # Simulate a missing-data library response. The numerical fallback must
    # not be presented as a verified physical-planet chart.
    with patch.object(swe, 'calc_ut', return_value=((15.0, 0, 0, 1.0, 0, 0), swe.FLG_MOSEPH)):
        try:
            E.body(2451545.0, 'Sun')
        except RuntimeError as e:
            assert 'cannot verify positions' in str(e)
        else:
            raise AssertionError('Unverified fallback was accepted')
print("PASS missing Swiss physical-planet data cannot silently fall back")

# Find a real direct-motion true-node instant within a month, without assuming
# that both nodes are always retrograde. Both charts use the same birth instant.
with calc_context(dict(node='true')):
    base = dt.datetime(2000, 1, 1, 12)
    for k in range(60):
        local = base + dt.timedelta(days=k)
        j = 2440587.5 + (local - epoch).total_seconds()/86400
        ns = swe.calc_ut(j, swe.TRUE_NODE, E.FL)[0][3]
        if ns > .001:
            break
    else:
        raise AssertionError('No positive true-node speed in fixture search')
    c = E.Chart('Fictional', tuple(local.timetuple()[:6]), 0, 28.6, 77.2, '', node='true')
    assert c.speed['Rahu'] == c.speed['Ketu'] == ns
    assert not c.retro('Rahu') and not c.retro('Ketu')
    rows = {r['planet']: r for r in planet_rows(c)}
    assert rows['Rahu']['retrograde'] is False and rows['Ketu']['retrograde'] is False
with calc_context(None):
    cmean = E.Chart('Fictional', tuple(local.timetuple()[:6]), 0, 28.6, 77.2, '', node='mean')
    assert cmean.speed['Rahu'] < 0 and cmean.retro('Rahu') and cmean.retro('Ketu')
    assert delta(cmean.pos['Rahu'], c.pos['Rahu']) > 0.01
print(f"PASS true-node direct motion at {local.isoformat()} UTC ({ns:+.7f} deg/day), mean node correctly retrograde")

# The factual chart exposed to all readers and its portable snapshot must
# agree, but traditional interpretation remains free to omit node Rx wording.
from kundali.snapshot import from_facts
from kundali.tools import chart_facts
for node in ('mean', 'true'):
    inp = app.norm_input(app._inp(app.Person(name='Fictional', date=local.date().isoformat(),
                   time=local.time().isoformat(), lat=28.6, lon=77.2, tz=0)))
    inp['v7_calc'] = dict(ayanamsa='lahiri', node=node, year='sidereal')
    now = dt.datetime(2026, 12, 12, 12)
    c, pj, _, facts = app.compute(inp, now)
    assert not pj['mismatch'], (node, pj['mismatch'])
    with calc_context(inp['v7_calc']):
        compact = {p['p']:p for p in chart_facts(facts)['planets']}
        snapshot = from_facts(facts, inp).chart
    for b in snapshot.natal.planets:
        assert compact[b.planet]['retro'] == b.retrograde == c.retro(b.planet)
        assert compact[b.planet]['sign'] == b.sign
        assert compact[b.planet]['house'] == b.house
print('PASS true/mean-node technical planet rows and portable chart snapshots agree')

# Independent first-MD balance formula and exact half-open period selection.
with calc_context(None):
    c = E.Chart('Fictional', (2000,1,1,16,20,0), 5.5, 28.6139, 77.209, '')
    moon = c.pos['Moon']
    star = int(moon*3/40)
    frac = moon*3/40 - star
    lord = E.VIM[star % 9]
    first_years = E.VY[lord]
    for mode, year in [('mean',365.25),('savana360',360),('truesid',None)]:
        timeline = c.vimshottari(3, mode=mode)
        D = Dasha(c, year_mode=mode)
        a,b = timeline[(lord,)]
        assert a <= c.local < b
        if year:
            assert abs((b-c.local).total_seconds() - (1-frac)*first_years*year*86400) < 0.001
            assert abs((c.local-a).total_seconds() - frac*first_years*year*86400) < 0.001
        else:
            birth_sun = c.pos['Sun']
            end_sun = E.body(E.jd_ut(b.year,b.month,b.day,b.hour,b.minute,b.second+b.microsecond/1e6,c.tz),'Sun')[0]
            assert delta(end_sun, birth_sun + (1-frac)*first_years*360) < .00001
        for level in (1,2,3):
            periods = sorted((x,y,k) for k,(x,y) in timeline.items() if len(k)==level)
            assert len(periods) == 9**level
            assert all(x<y for x,y,_ in periods)
            assert all(abs((left[1]-right[0]).total_seconds())<.001 for left,right in zip(periods,periods[1:]))
            for x,y,k in periods[1:]:
                assert D._find(D.lv[level],D.st[level],x)[2] == k
print("PASS Vimshottari first-period formula, 3 year conventions × 819 intervals, exact inclusive start at each boundary")
