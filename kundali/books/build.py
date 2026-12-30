"""Entry points the app calls: build_lifebook (v7) and build_diary (v8). Each returns (html, meta)."""
import datetime as dt
from .base import prepare


class Meta:
    pass


def _meta(E, F):
    from ..v7.report_v7 import PRED_KINDS, KIND
    from ..v7.extra import to_ics
    M = Meta(); M.facts = F; allw = E['allw']
    M.rect, M.years, M.windows, M.used, M.sav, M.kp, M.family, M.muhurta = E['rect'], E['years'], allw, E['used'], E['sav'], E['kp'], E['fam'], E['muh']
    top = [next((w for w in allw.get(kd, []) if not w.get('past')), None) for kd in PRED_KINDS]
    M.top = sorted([w for w in top if w], key=lambda w: w['start'])[:5]
    M.ics = to_ics([dict(w, label_en=KIND[w['kind']]['en']) for kd in PRED_KINDS for w in allw[kd]], E['muh'], E['nm_en'], E['now'])
    return M


def build_lifebook(inp, L='en', now=None, computed=None, pages=None):
    from .lifebook import render
    now = now or dt.datetime.now()
    inp, E, F, R = prepare(inp, L, now, computed)
    return render(inp, L, now, E, F, R), _meta(E, F)


def build_diary(inp, L='en', now=None, computed=None, pages=None):
    from .diary import render, prepare_topics, calendar, outlook_years
    now = now or dt.datetime.now()
    inp, E, F, R = prepare(inp, L, now, computed)
    report_now = E.get("now") or now
    status = F.marital_status
    topics = prepare_topics(F, report_now, status)
    # V8 has no independent forecast windows; metadata and calendar share the
    # exact periods printed in the report. Do not generate the old v7 calendar.
    M = Meta(); M.facts = F; M.ics = calendar(topics, report_now, getattr(F, "child", False), outlook_years(E, report_now), status)
    return render(inp, L, now, E, F, R, topics=topics), M
