#!/usr/bin/env python3
"""Backtest: does V7's timing beat chance on REAL life events?

Input CSV (one row per event; the same person can appear on several rows). Columns:
  id,gender,Y,M,D,h,mi,tz,lat,lon,kind,year,month
  - kind is one of: marriage, job, child, property, move, education (see KIND in kundali/v7/report_v7.py)
  - month may be empty. Use only dates you are sure of; remove names. Get explicit consent before using real people's data.

Run:   python tools/backtest.py my_events.csv            (prints a table, writes backtest_report.md next to the CSV)

For every event it asks two questions:
  1. STRICT TEST: on the event date, do the Vimshottari lords support the subject AND does Yogini or a Jupiter/Saturn transit agree?
  2. WINDOWS: does the event fall inside one of the (up to 5) windows the book would show for that subject?
and compares each hit rate with the CHANCE rate: the share of random dates (same person, same age range) that pass the same test.
"lift" = hit rate / chance rate. Lift near 1.0 means no better than luck. A one-sided binomial p-value is given.
With fewer than about 30 events per subject the numbers are noise: the report says so.
"""
import sys, os, csv, math, random, datetime as dt, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "vendor"))
from kundali.v7.report_v7 import mkchart, Dasha, significators, score_at, _fit_pass, windows, KIND, _fit_dates
from kundali.v7.extra import Chara


def binom_p_ge(k, n, p):
    """P(X >= k) for X ~ Binomial(n, p)."""
    if n == 0: return float("nan")
    return sum(math.comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k, n + 1))


def load(path):
    people = collections.OrderedDict()
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            p = people.setdefault(r["id"], dict(inp=dict(name_en=r["id"], Y=int(r["Y"]), M=int(r["M"]), D=int(r["D"]), h=int(r["h"]), mi=int(r["mi"]), s=0,
                                                         tz=float(r["tz"]), lat=float(r["lat"]), lon=float(r["lon"]), place_en="x"), gender=r.get("gender") or "M", events=[]))
            if r["kind"] not in KIND: raise SystemExit(f"unknown kind {r['kind']!r}; use one of {sorted(KIND)}")
            p["events"].append(dict(kind=r["kind"], year=int(r["year"]), month=int(r["month"]) if r.get("month") else None))
    return people


def run(path, now=None, samples_per_event=1):
    now = now or dt.datetime.now()
    stats = collections.defaultdict(lambda: dict(n=0, strict=0, win=0, base_sum=0.0, wincov_sum=0.0))
    for pid, p in load(path).items():
        inp = p["inp"]; birth = dt.datetime(inp["Y"], inp["M"], inp["D"], inp["h"], inp["mi"])
        cc = mkchart(inp, birth); D = Dasha(cc); C = Chara(cc)
        for e in p["events"]:
            k = e["kind"]; st = stats[k]; sig = significators(cc, k, p["gender"])
            a0, a1 = KIND[k]["age"]; t0 = birth + dt.timedelta(days=365.25 * a0)
            pts = [t0 + dt.timedelta(days=91 * i) for i in range(int((a1 - a0) * 4))]
            base = sum(1 for t in pts if _fit_pass(score_at(cc, D, sig, k, t, C))) / max(1, len(pts))
            hit = any(_fit_pass(score_at(cc, D, sig, k, d_, C)) for d_ in _fit_dates(e))
            ws, _ = windows(cc, D, k, p["gender"], birth, now, {}, C)
            d_ev = _fit_dates(e)[len(_fit_dates(e)) // 2]
            inwin = any(w["start"] <= d_ev <= w["end"] for w in ws)
            span = (a1 - a0) * 365.25
            cover = sum((w["end"] - w["start"]).days for w in ws) / max(1.0, span)
            st["n"] += 1; st["strict"] += hit; st["win"] += inwin; st["base_sum"] += base; st["wincov_sum"] += cover
    return stats


def report(stats):
    lines = ["| subject | events | strict-test hit | chance | lift | p-value | in a shown window | windows cover (chance) | note |", "|---|---|---|---|---|---|---|---|---|"]
    for k, s in sorted(stats.items()):
        n = s["n"]; hit = s["strict"] / n; base = s["base_sum"] / n; lift = hit / base if base > 0 else float("nan")
        p = binom_p_ge(s["strict"], n, base) if base > 0 else float("nan")
        note = "too few events (<30): noise" if n < 30 else ("beats chance" if (p < 0.05 and lift > 1.2) else "no clear edge over chance")
        lines.append(f"| {k} | {n} | {hit:.0%} | {base:.0%} | {lift:.2f} | {p:.3f} | {s['win']/n:.0%} | {s['wincov_sum']/n:.0%} | {note} |")
    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    path = sys.argv[1]
    md = report(run(path))
    print(md)
    out = os.path.join(os.path.dirname(os.path.abspath(path)), "backtest_report.md")
    open(out, "w", encoding="utf-8").write("# V7 backtest\n\n" + md + "\n\nLift near 1.0 = no better than chance.\n")
    print("\nwritten:", out)
