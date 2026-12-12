"""Portable chart data. The local MCP reader needs only Pydantic, never the calculator."""
import datetime as dt
from functools import lru_cache
import hashlib
import json
from pathlib import Path
from typing import Annotated, Literal, get_args

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator

Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
Planet = Literal["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
Sign = Literal["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio",
               "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
Star = Literal["Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra", "Punarvasu",
               "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni", "Hasta",
               "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha",
               "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha", "Purva Bhadrapada",
               "Uttara Bhadrapada", "Revati"]


class Record(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", allow_inf_nan=False)


class Options(Record):
    ayanamsa: Literal["lahiri", "kp", "raman"]
    node: Literal["mean", "true"]
    year: Literal["sidereal", "mean365", "360"]


def boundary_distance(degrees):
    """Arcseconds to the nearest D1 or D9 boundary. A D9 segment spans 12,000 arcseconds."""
    arc = degrees * 3600
    return {key: round(abs(arc - round(arc / span) * span), 3)
            for key, span in (("D1", 108000), ("D9", 12000))}


class Position(Record):
    sign: Sign
    absolute_degrees: float = Field(ge=0, lt=360)
    house: int = Field(ge=1, le=12)
    d9_sign: Sign


class Body(Position):
    planet: Planet
    retrograde: bool


class Natal(Record):
    lagna: Position
    planets: tuple[Body, ...] = Field(min_length=9, max_length=9)
    nakshatra: Star
    pada: int = Field(ge=1, le=4)

    @model_validator(mode="after")
    def check_positions(self):
        if tuple(b.planet for b in self.planets) != get_args(Planet):
            raise ValueError("Missing or unordered planets")
        signs = get_args(Sign)
        for p in (self.lagna, *self.planets):
            if signs[int(p.absolute_degrees // 30)] != p.sign or (
                    signs.index(p.sign) - signs.index(self.lagna.sign)) % 12 + 1 != p.house:
                raise ValueError("Inconsistent sign or whole-sign house")
        return self


class Period(Record):
    mahadasha: Planet
    antardasha: Planet
    start: AwareDatetime
    end_exclusive: AwareDatetime


class ChartData(Record):
    schema_version: Literal[1]
    engine_sha256: Digest
    swiss_version: str = Field(pattern=r"^[0-9.]{1,25}$")
    ephemeris_sha256: Digest
    options: Options
    birth_utc: AwareDatetime
    offset_seconds: int = Field(ge=-50400, le=50400)
    adjustment_seconds: int
    natal: Natal
    periods: tuple[Period, ...] = Field(min_length=81, max_length=81)

    @model_validator(mode="after")
    def check_periods(self):
        if not self.periods[0].start <= self.birth_utc < self.periods[8].end_exclusive:
            raise ValueError("Birth outside initial mahadasha")
        previous = None
        pairs = set()
        for p in self.periods:
            if p.start >= p.end_exclusive or (previous and previous != p.start):
                raise ValueError("Discontinuous timeline")
            previous = p.end_exclusive
            pairs.add((p.mahadasha, p.antardasha))
        if len(pairs) != 81:
            raise ValueError("Duplicate period")
        return self

    def period_at(self, instant: dt.datetime) -> Period:
        if instant.utcoffset() is None:
            raise ValueError("Include a UTC offset")
        if instant >= self.birth_utc:
            for p in self.periods:
                if p.start <= instant < p.end_exclusive:
                    return p
        raise ValueError("Outside the calculated timeline")

    def digest(self):
        data = json.dumps(self.model_dump(mode="json"), sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(data.encode()).hexdigest()


class Snapshot(Record):
    snapshot_id: Digest
    chart: ChartData

    @model_validator(mode="after")
    def check_id(self):
        if self.chart.digest() != self.snapshot_id:
            raise ValueError("Snapshot checksum mismatch")
        return self


def _fingerprint(files):
    h = hashlib.sha256()
    for path in files:
        h.update(path.name.encode())
        h.update(hashlib.sha256(path.read_bytes()).digest())
    return h.hexdigest()


@lru_cache(maxsize=1)
def _versions():
    from .engine import EPHE_DIR, swe
    root = Path(__file__).parent
    code = [root / f for f in ("engine.py", "analysis.py", "v7/tech.py", "report.py", "books/base.py")]
    return dict(engine_sha256=_fingerprint(code), swiss_version=swe.version,
                ephemeris_sha256=_fingerprint(sorted(Path(EPHE_DIR).glob("*.se1"))))


def chart_zone(hours):
    return dt.timezone(dt.timedelta(seconds=round(hours * 3600)))


def instant_utc(value):
    instant = dt.datetime.fromisoformat(value)
    if instant.utcoffset() is None:
        raise ValueError("Include a UTC offset or Z")
    return instant.astimezone(dt.timezone.utc)


def from_facts(facts, inp):
    """Capture the final, possibly rectified, chart. No second astronomical calculation."""
    from .engine import NAK, PL, SIGNS
    c = facts.c
    zone = chart_zone(c.tz)

    def utc(d):
        return d.replace(tzinfo=zone).astimezone(dt.timezone.utc)

    def pos(p):
        return dict(sign=SIGNS[c.sign(p)], absolute_degrees=c.asc if p == "Asc" else c.pos[p],
                    house=c.house(p), d9_sign=SIGNS[c.varga(p, 9)])

    natal = Natal(lagna=pos("Asc"), nakshatra=NAK[facts.nak], pada=facts.pada,
                  planets=[Body(planet=p, retrograde=c.retro(p), **pos(p)) for p in PL])
    original = dt.datetime(*(inp[k] for k in ("Y", "M", "D", "h", "mi")), inp.get("s", 0))
    rows = sorted((a, b, *k) for k, (a, b) in facts.T.items() if len(k) == 2)
    periods = [Period(mahadasha=md, antardasha=ad, start=utc(a),
                      end_exclusive=utc(rows[i+1][0] if i+1 < len(rows) else b))
               for i, (a, b, md, ad) in enumerate(rows)]
    data = ChartData(schema_version=1, **_versions(), options=c.options, birth_utc=utc(c.local),
                     offset_seconds=round(c.tz * 3600), adjustment_seconds=int((c.local-original).total_seconds()),
                     natal=natal, periods=periods)
    return Snapshot(snapshot_id=data.digest(), chart=data)
