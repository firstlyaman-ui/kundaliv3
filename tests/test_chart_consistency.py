"""Regression checks for worker initialization, chart conventions and exact boundaries."""
import datetime as dt
import itertools
import math
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app
from kundali.engine import nak_of, varga_sign, swe
from kundali.books.base import prepare
from kundali.report import chart_mismatch
from kundali.trust import settings_html
from kundali.v7.tech import AYANAMSA_SWE

now = dt.datetime(2026, 12, 12, 12)
birth = dict(name="Synthetic", date="2000-01-01", time="16:20:00",
             lat=28.6139, lon=77.209, tz_name="Asia/Kolkata", place="Delhi")


def worker():
    inp = app._inp(app.Person(**birth))
    c, pj, _, facts = app.compute(inp, now)
    assert not pj["mismatch"], pj["mismatch"]
    english = lambda hi, en: en
    comparison = settings_html(c, english, english)
    assert "1 arcminute" in comparison and "2 arcminutes" in comparison
    shifted = [[p, [s, deg + (0.02 if p == "1" else 0)]] for p, (s,deg) in pj["rasi"]]
    assert chart_mismatch(c, {"rasi":shifted}) == ["Moon"]
    assert "Asc" in chart_mismatch(c, {"rasi": []})
    assert "Moon" in chart_mismatch(c, {"rasi": [["1", [6, 1.0]]]})
    # Geometric check from local sidereal time and obliquity, without houses_ex.
    theta = math.radians(swe.sidtime(c.jd) * 15 + birth["lon"])
    eps = math.radians(swe.calc_ut(c.jd, swe.ECL_NUT)[0][0])
    lat = math.radians(birth["lat"])
    tropical = math.degrees(math.atan2(math.cos(theta),
        -math.sin(theta)*math.cos(eps) - math.tan(lat)*math.sin(eps)))
    assert abs((tropical - c.ayan) % 360 - c.asc) < 1e-5
    assert abs(c.asc - 60.376070) < 0.001 and c.lagna == 2
    # Gemini starts its navamsha sequence in Libra. Moon is in Swati pada 4.
    assert c.varga("Asc", 9) == 6 and c.varga("Moon", 9) == 11
    assert nak_of(c.pos["Moon"]) == (14, 4)
    # Jupiter in Aries is seventh from Libra. Sun and Mercury share Sagittarius.
    yogas = dict(facts.yogas())
    assert yogas["gajakesari"]["h"] == 7 and "budhaditya" in yogas
    assert "hamsa" not in yogas
    end = facts.T[("Saturn", "Venus")][1]
    assert end.date() == dt.date(2027, 6, 25)
    # With 360-day years the end can be derived directly from Swati balance.
    balance = (200 - c.pos["Moon"]) * 3 / 40 * 18
    years = balance + 16 + 19 * (19 + 17 + 7 + 20) / 120
    alt = c.vimshottari(2, mode="savana360")[("Saturn", "Venus")][1]
    assert abs((alt - c.local).total_seconds() - years*360*86400) < 1
    return c.asc, c.pos, end


with ThreadPoolExecutor(1) as pool:
    assert pool.submit(worker).result() == pool.submit(worker).result()

for i in range(108):
    start = i * 360 / 108
    assert nak_of(start) == (i // 4, i % 4 + 1)
    assert varga_sign(start, 9) == i % 12
    if i:
        assert varga_sign(math.nextafter(start, 0), 9) == (i-1) % 12


def convention(choice):
    ayan, node, year = choice
    opts = dict(ayanamsa=ayan, node=node, year=year)
    inp = app.norm_input(app._inp(app.Person(**birth)))
    inp["v7_calc"] = opts
    computed = app.compute(inp, now)
    assert not computed[1]["mismatch"], (choice,computed[1]["mismatch"])
    _, E, F, _ = prepare(inp, "en", now, computed)
    assert E["opts"] == opts and E["cc"] is F.c
    assert F.c.node == node and E["D"].at(now) == F.cur_pd
    assert E["D"]._find(E["D"].lv[1], E["D"].st[1], now)[:2] == F.T[F.cur_md]
    # Check actual numbers, not just the option labels.
    assert abs(F.c.ayan - {"lahiri":23.85322,"kp":23.756,"raman":22.40692}[ayan]) < 0.01
    assert (F.c.pos["Rahu"] == F.c.true_rahu[0]) == (node == "true")
    return choice


choices = list(itertools.product(AYANAMSA_SWE, ["mean", "true"], ["sidereal", "mean365", "360"]))
with ThreadPoolExecutor(3) as pool:
    assert list(pool.map(convention, choices)) == choices
worker()
print("Worker, geometry, navamsha, 108 lunar quarters, yoga, dasha and 18 settings combinations passed")
