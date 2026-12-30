"""Shared preparation for the three books: run the timing engine once and build the one Reading."""
import datetime as dt
from .reading import Reading


def prepare(inp, L, now=None, computed=None):
    from ..v7.report_v7 import engine
    from ..v7.tech import calc_context, norm_calc
    from ..translit import name_hi as _nh
    now = now or dt.datetime.now()
    if not inp.get('place_hi') and inp.get('place_en'): inp = dict(inp, place_hi=_nh(inp['place_en']))
    if not inp.get('name_hi') and inp.get('name_en'): inp = dict(inp, name_hi=_nh(inp['name_en']))
    opts = norm_calc(inp.get('v7_calc'))
    with calc_context(opts):
        from ..report import compute
        if not computed or norm_calc(getattr(computed[0], "options", None)) != opts:
            computed = compute(inp, now)
        E = engine(inp, L, now, computed, opts)
        if E['rect'].get('offset', 0):
            used = E['used']
            q = dict(inp, Y=used.year, M=used.month, D=used.day, h=used.hour, mi=used.minute, s=used.second)
            computed = compute(q, now)
        F = computed[3]
        F.marital_status = "unspecified" if getattr(F,"child",False) else (inp.get("marital_status") or "unspecified")
        R = Reading(F, E, inp.get('gender', 'M'), now)
    return inp, E, F, R
