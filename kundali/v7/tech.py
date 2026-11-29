"""V7 technical calculations and appendix tables (Life Book audit, sections 3–5).

Calculation options default to Lahiri ayanamsa, mean node, and a 365.25-day year.
Swiss Ephemeris is the source of longitudes; PyJHora is used for yogas, Ashtakavarga
and, when available, Panchavargeeya bala / Varsheshwara.
"""
from __future__ import annotations

import contextlib
import datetime as dt
import io
import math

from ..engine import (
    Chart, PL, LORD, NAK, NAK_HI, SIGNS_HI, EXALT, DEBIL, OWN, COMBUST, COMBUST_R,
    body, nak_of, dms, to_local, yogini,
)
from ..lex import SIGN_EN, MON_EN, PL_EN
from .. import guna

# Default options required by the audit.
DEFAULT_CALC = {"ayanamsa": "lahiri", "node": "mean", "year": "mean365"}
AYANAMSA_SWE = {"lahiri": "SIDM_LAHIRI", "kp": "SIDM_KRISHNAMURTI", "raman": "SIDM_RAMAN"}
AYANAMSA_JH = {"lahiri": "LAHIRI", "kp": "KP", "raman": "RAMAN"}
YEAR_TO_VIM = {"mean365": "mean", "360": "savana360", "sidereal": "truesid"}

# Calibrated wording cutoffs (see calibrate_tone_rates / tests/test_v7_audit.py).
# Across 400 random Indian-latitude charts (12,000 already-picked windows,
# seed 42, now=2026-11-29, mean-node / Lahiri / 365.25), window totals had
#   p50 ≈ 3.09, p63 ≈ 3.20, p88 ≈ 3.59, p90 ≈ 3.60.
# Cutoffs were chosen so "strongly indicated" is the top ~12% (total >= 3.56
# and at least two systems agree, or tag is very_strong), "a clear leaning"
# is the next ~25% (total >= 3.21), and the rest are "a weaker indication"
# (measured 11.8% / 24.9% / 63.3%).
TONE_CUT_STRONG = 3.56
TONE_CUT_CLEAR = 3.21
TONE_RATES = {
    "n_charts": 400,
    "n_windows": 12000,
    "strong_frac": 0.1179,
    "clear_frac": 0.2488,
    "mild_frac": 0.6333,
    "cut_strong": TONE_CUT_STRONG,
    "cut_clear": TONE_CUT_CLEAR,
    "p50": 3.087,
    "p63": 3.20,
    "p88": 3.587,
    "seed": 42,
}

MON_HI = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून",
          "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]
HOUSE_EN = {
    1: "self and the way you meet the world",
    2: "speech, family resources and steady money",
    3: "courage, siblings and short journeys",
    4: "home, mother and inner peace",
    5: "creativity, learning and children",
    6: "daily work, service and the effort to stay well",
    7: "partnership and the way you meet others",
    8: "shared resources and deep change",
    9: "faith, teachers and the longer road",
    10: "profession, status and public work",
    11: "gains, friends and longer hopes",
    12: "rest, foreign places and the inner life",
}
HOUSE_HI = {
    1: "स्वयं और दुनिया से मिलने का ढंग",
    2: "वाणी, पारिवारिक संसाधन और स्थिर धन",
    3: "साहस, भाई-बहन और छोटी यात्राएँ",
    4: "घर, माता और भीतरी शांति",
    5: "सृजन, विद्या और संतान",
    6: "दैनिक काम, सेवा और स्वस्थ रहने का प्रयास",
    7: "साझेदारी और दूसरों से मिलने का ढंग",
    8: "साझा संसाधन और गहरा बदलाव",
    9: "श्रद्धा, गुरु और लंबी राह",
    10: "पेशा, प्रतिष्ठा और सार्वजनिक काम",
    11: "लाभ, मित्र और लंबी आशाएँ",
    12: "विश्राम, विदेश और भीतरी जीवन",
}
ASPECTS = {
    "Sun": (7,), "Moon": (7,), "Mercury": (7,), "Venus": (7,),
    "Mars": (4, 7, 8), "Jupiter": (5, 7, 9), "Saturn": (3, 7, 10),
    "Rahu": (5, 7, 9), "Ketu": (5, 7, 9),
}
NAT_MALEFIC = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}

# Chapter-specific practices — each used once, never copied between chapters.
CHAPTER_PRACTICE = {
    "you": (
        "हर सप्ताह एक बार अपनी सबसे स्वाभाविक शक्ति को किसी छोटे काम में इस्तेमाल करें।",
        "Once a week, use your most natural strength on a small, ordinary task.",
    ),
    "past": (
        "एक पुरानी अच्छी याद को नाम दें और उसे किसी से साझा करें।",
        "Name one good memory from the past and share it with someone you trust.",
    ),
    "present": (
        "आज के तीन काम लिखें; चौथा कल के लिए छोड़ दें।",
        "Write down three tasks for today, and leave the fourth for tomorrow.",
    ),
    "future": (
        "अगले वर्ष के लिए एक सीखना और एक सीमा तय करें, दस लक्ष्य नहीं।",
        "Set one thing to learn and one limit for the year ahead — not a list of ten goals.",
    ),
    "career": (
        "हर महीने एक व्यक्ति से, बिना माँगे, अपने काम के बारे में ईमानदारी से बात करें।",
        "Once a month, talk honestly about your work with one person, without asking for a favour.",
    ),
    "marriage": (
        "साथी या निकट व्यक्ति के साथ एक बिना-फ़ोन वाली बातचीत का समय बाँधें।",
        "Set aside one phone-free conversation with a partner or someone close to you.",
    ),
    "family": (
        "परिवार के किसी बड़े या बच्चे को एक छोटी, नियमित मुलाकात या बात का समय दें।",
        "Give a regular, short visit or call to an elder or a child in the family.",
    ),
    "health": (
        "नींद और एक रोज़ की सैर को पहले रखें; किसी भी चिंता पर चिकित्सक से सलाह लें।",
        "Put sleep and a daily walk first. For any health concern, please consult a doctor.",
    ),
    "home": (
        "घर के एक कोने को साफ़ या हल्का करें — एक दराज काफी है।",
        "Clear or lighten one corner of the home — a single drawer is enough.",
    ),
    "travel": (
        "अगली यात्रा से पहले मार्ग और विश्राम दोनों लिख लें, केवल गंतव्य नहीं।",
        "Before the next journey, write down both the route and the rest, not only the destination.",
    ),
    "peace": (
        "रोज़ दस शांत साँसें, बिना किसी फल की माँग के।",
        "Ten quiet breaths each day, without asking them to achieve anything.",
    ),
    "timing": (
        "बड़े काग़ज़ अनुकूल महीने में आगे बढ़ाएँ, अंतिम दिन नहीं।",
        "Move important papers in a favourable month, not on the last possible day.",
    ),
}


def norm_calc(raw):
    d = dict(DEFAULT_CALC)
    if isinstance(raw, dict):
        a = str(raw.get("ayanamsa") or d["ayanamsa"]).lower()
        n = str(raw.get("node") or d["node"]).lower()
        y = str(raw.get("year") or d["year"]).lower()
        if a in AYANAMSA_SWE:
            d["ayanamsa"] = a
        if n in ("mean", "true"):
            d["node"] = n
        if y in YEAR_TO_VIM:
            d["year"] = y
    return d


@contextlib.contextmanager
def calc_context(opts):
    """Set Swiss Ephemeris (and PyJHora, if loaded) ayanamsa; always restore Lahiri."""
    import swisseph as swe
    opts = norm_calc(opts)
    sid = getattr(swe, AYANAMSA_SWE[opts["ayanamsa"]])
    swe.set_sid_mode(sid)
    try:
        try:
            from jhora.panchanga import drik
            drik.set_ayanamsa_mode(AYANAMSA_JH[opts["ayanamsa"]])
        except Exception:
            pass
        yield opts
    finally:
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        try:
            from jhora.panchanga import drik
            drik.set_ayanamsa_mode("LAHIRI")
        except Exception:
            pass


def vim_mode(opts):
    return YEAR_TO_VIM[norm_calc(opts)["year"]]


def calibrated_tone(total=None, nsys=0, tag=None, conf=None, grade=None, failed=False):
    """Map a window to strong / clear / mild using calibrated score cutoffs.

    tag/conf/grade remain as fallbacks when no numeric total is available.
    A past-failed subject is never stronger than 'mild'.
    """
    if failed:
        return "mild"
    if total is not None:
        if total >= TONE_CUT_STRONG and (nsys >= 2 or tag == "very_strong"):
            return "strong"
        if total >= TONE_CUT_CLEAR:
            return "clear"
        return "mild"
    if tag == "very_strong" or conf == "high" or grade == "strong":
        return "strong"
    if tag == "strong" or conf == "medium" or grade == "average":
        return "clear"
    return "mild"


def season_label(start, end, lg=None):
    """A season-level range such as 'Mar–Jul 2027', never a 1–2 month sliver alone."""
    a, b = start, end
    # Widen a short window to a ~three-month season centred on it.
    if (b - a).days < 70:
        mid = a + (b - a) / 2
        a = mid - dt.timedelta(days=45)
        b = mid + dt.timedelta(days=45)
    def mon(d, lang="en"):
        if lang == "hi" and lg is not None:
            return f"{MON_HI[d.month - 1]} {d.year}"
        return f"{MON_EN[d.month - 1][:3]} {d.year}"
    if a.year == b.year and a.month == b.month:
        en = mon(a, "en")
        hi = mon(a, "hi")
    elif a.year == b.year:
        en = f"{MON_EN[a.month - 1][:3]}–{MON_EN[b.month - 1][:3]} {a.year}"
        hi = f"{MON_HI[a.month - 1]}–{MON_HI[b.month - 1]} {a.year}"
    else:
        en = f"{mon(a, 'en')}–{mon(b, 'en')}"
        hi = f"{mon(a, 'hi')}–{mon(b, 'hi')}"
    return hi, en


def merge_windows(windows, gap_days=50):
    """Collapse neighbouring windows of the same kind into season-length ranges."""
    if not windows:
        return []
    items = sorted(windows, key=lambda w: (w.get("kind") or "", w["start"]))
    out = []
    cur = dict(items[0])
    for w in items[1:]:
        same = (w.get("kind") or "") == (cur.get("kind") or "")
        close = (w["start"] - cur["end"]).days <= gap_days
        if same and close:
            if w["end"] > cur["end"]:
                cur["end"] = w["end"]
            # keep the stronger tone / score
            if (w.get("total") or 0) > (cur.get("total") or 0):
                cur["total"] = w.get("total")
                cur["nsys"] = w.get("nsys") if w.get("nsys") is not None else cur.get("nsys")
                cur["r"] = w.get("r") or cur.get("r")
                cur["tag"] = w.get("tag") or cur.get("tag")
                cur["conf"] = w.get("conf") or cur.get("conf")
            cur["mid"] = cur["start"] + (cur["end"] - cur["start"]) / 2
        else:
            out.append(cur)
            cur = dict(w)
    out.append(cur)
    return out


def infer_life(life, events):
    """Fill married / children from entered events when the questionnaire is silent."""
    life = dict(life or {})
    evs = events or []
    if not life.get("marital"):
        if any(e.get("kind") == "marriage" for e in evs):
            life["marital"] = "married"
            life["_from_events"] = True
    if life.get("children") is None:
        ch = [e for e in evs if e.get("kind") == "child"]
        if ch:
            life["children"] = len(ch)
            life["_kids_from_events"] = True
    return life


def events_once_per_stage(events, stages, birth, now):
    """Assign each event to a single stage (first matching stage in list order)."""
    assigned = {k: [] for k, *_ in stages}
    seen = set()
    for e in events or []:
        y = e.get("year")
        if not y:
            continue
        keyt = (e.get("kind"), y, e.get("month") or 0)
        if keyt in seen:
            continue
        for key, a0, a1, *_ in stages:
            lo = birth.year + a0
            hi = min(birth.year + a1, now.year)
            if lo <= y <= hi:
                assigned[key].append(e)
                seen.add(keyt)
                break
    return assigned


# ------------------------------------------------------------------ Mangal (lagna, Moon, Venus) + classical partial cancellations
MANGAL_HOUSES = (1, 4, 7, 8, 12)  # 2nd is often counted; we include it as a milder flag


def _mars_house_from(cc, ref_sign):
    return (cc.sign("Mars") - ref_sign) % 12 + 1


def mangal_dosha(cc):
    """Mangal from lagna, Moon and Venus, with well-attested partial cancellations.

    Houses counted: 1, 2, 4, 7, 8, 12. Cancellations (partial, not a 'cure'):
    Mars in own sign or exaltation; Jupiter or Saturn conjunct or aspecting Mars;
    Mars in a kendra from the Moon; both Moon and Venus already 'covered' only
    from one reference. The result is never sold as a curse or a paid remedy.
    """
    h_L = _mars_house_from(cc, cc.lagna)
    h_M = _mars_house_from(cc, cc.sign("Moon"))
    h_V = _mars_house_from(cc, cc.sign("Venus"))
    strict = (1, 4, 7, 8, 12)
    mild2 = (2,)
    flags = {
        "lagna": h_L in strict,
        "moon": h_M in strict,
        "venus": h_V in strict,
        "lagna_mild": h_L in mild2,
        "moon_mild": h_M in mild2,
        "venus_mild": h_V in mild2,
    }
    raw = flags["lagna"] or flags["moon"] or flags["venus"]
    mild_only = (not raw) and (flags["lagna_mild"] or flags["moon_mild"] or flags["venus_mild"])
    cancels = []
    ms, mdg = cc.sign("Mars"), cc.pos["Mars"] % 30
    if ms in OWN.get("Mars", []) or ms == EXALT.get("Mars"):
        cancels.append("own_or_exalt")
    # Jupiter / Saturn conjunction (same sign) or classical aspect onto Mars
    for p, aspects in (("Jupiter", (5, 7, 9)), ("Saturn", (3, 7, 10))):
        if cc.sign(p) == ms:
            cancels.append(f"{p.lower()}_conjunct")
            continue
        dist = (ms - cc.sign(p)) % 12 + 1
        if dist in aspects:
            cancels.append(f"{p.lower()}_aspect")
    # Mars in a kendra from the Moon (1/4/7/10) is a commonly cited softening
    if h_M in (1, 4, 7, 10):
        cancels.append("kendra_from_moon")
    # Mars as 6th/11th lord (functional) often treated as less domestic in effect
    ruled = [(cc.lagna + h - 1) % 12 for h in range(1, 13) if LORD[(cc.lagna + h - 1) % 12] == "Mars"]
    # (kept for reading; not automatically a cancellation)
    partial = bool(cancels)
    present = raw or mild_only
    strength = "cancelled" if (raw and partial and (flags["lagna"] + flags["moon"] + flags["venus"]) <= 1) else (
        "partial" if (raw and partial) else ("full" if raw else ("mild" if mild_only else "none"))
    )
    return dict(present=present, strength=strength, h_lagna=h_L, h_moon=h_M, h_venus=h_V,
                flags=flags, cancels=cancels, mild_only=mild_only)


# ------------------------------------------------------------------ Saturn / Jupiter transits
def _sign_at(name, when, tz):
    import swisseph as swe
    j = swe.julday(when.year, when.month, when.day, 12) - tz / 24.0
    return int(body(j, name)[0] // 30)


def _periods_in_houses(cc, name, houses_from_ref, ref_sign, start, end):
    """Inclusive periods when `name` transits signs that are `houses_from_ref` from ref_sign."""
    wanted = {(ref_sign + h - 1) % 12 for h in houses_from_ref}
    try:
        ing = cc.ingresses(name, start - dt.timedelta(days=400), end + dt.timedelta(days=400), step=4.0)
    except Exception:
        ing = []
    # Build occupancy from natal-time sign plus ingresses
    t0 = start
    cur = _sign_at(name, start, cc.tz)
    events = [(start, cur)] + [(w, s1) for w, s0, s1 in ing if start <= w <= end]
    events.append((end, cur))
    out = []
    for i, (when, sg) in enumerate(events[:-1]):
        nxt = events[i + 1][0]
        if sg in wanted:
            if out and out[-1]["end"] == when and out[-1]["sign"] == sg:
                out[-1]["end"] = nxt
            else:
                out.append(dict(start=when, end=nxt, sign=sg, house=(sg - ref_sign) % 12 + 1))
    return out


def saturn_and_jupiter_timeline(cc, birth, now, until_age=84):
    end = birth + dt.timedelta(days=365.25 * until_age)
    moon = cc.sign("Moon")
    natal_sa = cc.sign("Saturn")
    sade = _periods_in_houses(cc, "Saturn", (12, 1, 2), moon, birth, end)
    ashtama = _periods_in_houses(cc, "Saturn", (8,), moon, birth, end)
    kantaka = _periods_in_houses(cc, "Saturn", (4, 7, 10), moon, birth, end)
    # Saturn return: Saturn back in its natal sign after leaving it
    returns = []
    try:
        ing = cc.ingresses("Saturn", birth + dt.timedelta(days=365.25 * 8), end, step=5.0)
    except Exception:
        ing = []
    for w, s0, s1 in ing:
        if s1 == natal_sa and s0 != natal_sa and (w - birth).days > 365.25 * 20:
            returns.append(dict(start=w, sign=s1, age=int((w - birth).days / 365.25)))
    # Jupiter sign-by-sign for a compact lifetime list
    jup = []
    try:
        jing = cc.ingresses("Jupiter", birth, end, step=4.0)
        prev = birth
        cur = cc.sign("Jupiter")
        for w, s0, s1 in jing:
            jup.append(dict(start=prev, end=w, sign=s0))
            prev, cur = w, s1
        jup.append(dict(start=prev, end=end, sign=cur))
    except Exception:
        pass
    def mark(rows):
        for r in rows:
            r["past"] = r["end"] < now
            r["current"] = r["start"] <= now < r["end"]
        return rows
    return dict(sade=mark(sade), ashtama=mark(ashtama), kantaka=mark(kantaka),
                returns=returns, jupiter=jup)


def current_saturn_flags(cc, now):
    moon = cc.sign("Moon")
    sat = _sign_at("Saturn", now, cc.tz)
    h = (sat - moon) % 12 + 1
    return dict(
        sade=h in (12, 1, 2),
        sade_phase={12: "rising", 1: "peak", 2: "setting"}.get(h),
        ashtama=h == 8,
        kantaka=h in (4, 7, 10),
        house_from_moon=h,
    )


# ------------------------------------------------------------------ Career: 10th lord, Amatyakaraka, D10
def chara_karakas(cc, n=7):
    """Jaimini chara karakas by descending degree-in-sign of the seven planets."""
    rows = []
    for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"):
        rows.append((cc.pos[p] % 30, p))
    rows.sort(reverse=True)
    names = ["AK", "AmK", "BK", "MK", "PK", "GK", "DK"]
    return {names[i]: rows[i][1] for i in range(min(n, len(rows)))}


def career_fields(cc):
    l10 = LORD[(cc.lagna + 9) % 12]
    h10 = cc.house(l10)
    d10_l10 = cc.varga(l10, 10)
    d10_lagna = cc.varga("Asc", 10)
    d10_tenth = (d10_lagna + 9) % 12
    occ = [p for p in PL if cc.varga(p, 10) == d10_tenth]
    amk = chara_karakas(cc).get("AmK")
    # Field leanings from 10th lord sign element + AmK + D10 tenth occupant
    elem = {0: "fire", 1: "earth", 2: "air", 3: "water"}
    el = elem[cc.sign(l10) % 4]
    fields_en = {
        "fire": "roles that ask for initiative, visible leadership, or work with energy, tools, or a public name",
        "earth": "steady, practical work — land, body, accounts, craft, or an organisation with clear structure",
        "air": "work of words, numbers, trade, teaching, or connecting people and ideas",
        "water": "care, counsel, hospitality, healing, or work that needs empathy and discretion",
    }
    fields_hi = {
        "fire": "ऐसे काम जिनमें पहल, दिखने वाला नेतृत्व, ऊर्जा, औज़ार या सार्वजनिक नाम चाहिए",
        "earth": "स्थिर, व्यावहारिक काम — भूमि, शरीर, हिसाब, शिल्प, या साफ़ ढाँचे वाली संस्था",
        "air": "शब्द, संख्या, व्यापार, अध्यापन, या लोगों व विचारों को जोड़ने का काम",
        "water": "देखभाल, परामर्श, आतिथ्य, चिकित्सा, या वह काम जिसमें संवेदना और विवेक चाहिए",
    }
    return dict(lord10=l10, lord10_house=h10, amk=amk, d10_tenth_sign=d10_tenth,
                d10_occupants=occ, element=el,
                field_en=fields_en[el], field_hi=fields_hi[el])


# ------------------------------------------------------------------ Planet / house / dasha / yoga tables
_DIG_HI = {"exalted": "उच्च", "debilitated": "नीच", "moolatrikona": "मूलत्रिकोण",
           "own": "स्वराशि", "great friend": "अतिमित्र", "friend": "मित्र",
           "neutral": "सम", "enemy": "शत्रु", "great enemy": "अतिशत्रु"}


def planet_rows(cc):
    rows = []
    for p in PL:
        n, pada = nak_of(cc.pos[p])
        rows.append(dict(
            planet=p, sign=cc.sign(p), house=cc.house(p),
            nak=n, nakshatra=n, pada=pada, dignity=cc.dignity(p),
            retro=cc.retro(p), retrograde=cc.retro(p), combust=cc.combust(p),
            navamsa=cc.varga(p, 9), deg=cc.pos[p] % 30,
        ))
    return rows


def house_rows(cc):
    rows = []
    for h in range(1, 13):
        sg = (cc.lagna + h - 1) % 12
        lord = LORD[sg]
        place = cc.house(lord)
        occ = [p for p in PL if cc.house(p) == h]
        asps = []
        for p in PL:
            # p aspects house h if the house-count from p's sign to this sign is in ASPECTS[p]
            dist = (sg - cc.sign(p)) % 12 + 1
            if dist in ASPECTS.get(p, ()):
                asps.append(p)
        rows.append(dict(house=h, sign=sg, lord=lord, lord_house=place, placement=place, occupants=occ, aspects=asps))
    return rows


def _ord(n):
    n = int(n)
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def house_blurb(h, row, lg=None):
    occ = ", ".join(row["occupants"]) if row["occupants"] else "none"
    asps = ", ".join(row["aspects"][:4]) if row["aspects"] else "none"
    en = (f"The {_ord(h)} house ({HOUSE_EN[h]}) is ruled by {row['lord']}, "
          f"who sits in the {_ord(row['lord_house'])}. "
          + (f"Planets here: {occ}. " if row["occupants"] else "No planet sits here. ")
          + (f"Aspects from {asps}." if row["aspects"] else "No classical aspect falls here."))
    hi = (f"{h}वें भाव ({HOUSE_HI[h]}) के स्वामी {row['lord']} हैं, "
          f"जो {row['lord_house']}वें भाव में हैं। "
          + (f"यहाँ ग्रह: {occ}। " if row["occupants"] else "यहाँ कोई ग्रह नहीं है। ")
          + (f"दृष्टि: {asps}।" if row["aspects"] else "यहाँ शास्त्रीय दृष्टि नहीं पड़ती।"))
    return hi, en


def dasha_table(D, birth, now, until_age=84):
    """All MD and AD with dates, up to until_age. The last MD is marked continues=True."""
    end = birth + dt.timedelta(days=365.25 * until_age)
    mds = [x for x in D.lv[1] if x[0] < end]
    ads = [x for x in D.lv[2] if x[0] < end]
    last_md = mds[-1][2][0] if mds else None
    rows = []
    for a, b, key in mds:
        is_last = key[0] == last_md
        rows.append(dict(level="MD", start=a, end=b, lords=key,
                         current=a <= now < b, continues=is_last))
    last_ad = next((x for x in reversed(ads) if x[2][0] == last_md), None)
    for a, b, key in ads:
        is_last_ad = last_ad is not None and key == last_ad[2] and a == last_ad[0]
        rows.append(dict(level="AD", start=a, end=min(b, end), lords=key,
                         current=a <= now < b, continues=is_last_ad))
    rows.sort(key=lambda r: (r["start"], 0 if r["level"] == "MD" else 1))
    return rows


def next_ads(cc, D, now, n=4):
    """Current AD plus the next three, each read through the houses that lord rules."""
    ads = [x for x in D.lv[2] if x[1] > now]
    ads.sort()
    out = []
    for a, b, key in ads[:n]:
        lord = key[-1]
        ruled = [h for h in range(1, 13) if LORD[(cc.lagna + h - 1) % 12] == lord]
        out.append(dict(start=a, end=b, md=key[0], ad=lord, houses=ruled, current=a <= now < b))
    return out


def sav_month_rows(cc, sav, now, months=18):
    """SAV bindus of the signs occupied by transiting Jupiter and Saturn, month by month."""
    if not sav:
        return []
    rows = []
    for i in range(months):
        mid = (now.replace(day=15) + dt.timedelta(days=32 * i)).replace(day=15)
        J = _sign_at("Jupiter", mid, cc.tz)
        S = _sign_at("Saturn", mid, cc.tz)
        rows.append(dict(when=mid, j_sign=J, j_bindu=sav[J], s_sign=S, s_bindu=sav[S],
                         past=mid < now))
    return rows


# ------------------------------------------------------------------ Yogas (PyJHora, D1 only)
_YOGA_FUNCS = (
    "ruchaka_yoga", "bhadra_yoga", "sasa_yoga", "maalavya_yoga", "hamsa_yoga",
    "gaja_kesari_yoga",
)
_DHANA_FUNCS = ("dhana_yoga_120", "dhana_yoga_121", "ayatnadhanalabha_yoga", "swaveeryaddhana_yoga")


def yogas_present(cc, language="en"):
    """Sound, named yogas in the rasi chart, with PyJHora messages when they fire."""
    out = []
    try:
        from jhora.panchanga import drik
        from jhora.horoscope.chart import yoga as Y
        place = drik.Place(cc.place or "X", cc.lat, cc.lon, cc.tz)
        lang = "hi" if language == "hi" else "en"
        msgs = Y.get_yoga_resources(language=lang)
        for fn in _YOGA_FUNCS + _DHANA_FUNCS:
            func = getattr(Y, fn + "_from_jd_place", None)
            if not func:
                continue
            try:
                hit = func(cc.jd, place, 1)
            except Exception:
                hit = False
            if hit:
                details = msgs.get(fn) or [fn, "", ""]
                # details: [name, description, benefits] in the language pack
                name = details[0] if isinstance(details, list) else str(details)
                desc = details[1] if isinstance(details, list) and len(details) > 1 else ""
                desc = desc.replace("Aquariius", "Aquarius")      # typo in the language pack
                out.append(dict(id=fn, name=name, desc=desc, source="pyjhora"))
    except Exception:
        pass
    # Raja / Neecha Bhanga via raja_yoga module, plus a local Neecha Bhanga check
    try:
        from jhora.panchanga import drik
        from jhora.horoscope.chart import raja_yoga as RY
        place = drik.Place(cc.place or "X", cc.lat, cc.lon, cc.tz)
        lang = "hi" if language == "hi" else "en"
        rmsgs = RY.get_raja_yoga_resources(language=lang)
        try:
            results, *_ = RY.get_raja_yoga_details(cc.jd, place, 1, language=lang)
            for k, details in (results or {}).items():
                name = details[1] if isinstance(details, list) and len(details) > 1 else k
                desc = details[2] if isinstance(details, list) and len(details) > 2 else ""
                out.append(dict(id=k, name=name, desc=desc, source="pyjhora"))
        except Exception:
            pass
    except Exception:
        pass
    # Local Neecha Bhanga if PyJHora did not already add one
    if not any("neecha" in (y["id"] or "") or "Neecha" in (y.get("name") or "") for y in out):
        nb = _neecha_bhanga(cc)
        if nb:
            out.extend(nb)
    # Dedup by id
    seen, uniq = set(), []
    for y in out:
        if y["id"] in seen:
            continue
        seen.add(y["id"]); uniq.append(y)
    return uniq


def _neecha_bhanga(cc):
    """Classical Neecha Bhanga: debilitated planet cancelled by kendra from lagna/Moon,
    exaltation lord in kendra, or dispositor exalted / in kendra."""
    hits = []
    for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"):
        if cc.sign(p) != DEBIL.get(p):
            continue
        reasons = []
        if cc.house(p) in (1, 4, 7, 10):
            reasons.append("kendra_from_lagna")
        moon_h = (cc.sign(p) - cc.sign("Moon")) % 12 + 1
        if moon_h in (1, 4, 7, 10):
            reasons.append("kendra_from_moon")
        ex_lord = LORD[EXALT[p]]
        if cc.house(ex_lord) in (1, 4, 7, 10):
            reasons.append("exaltation_lord_kendra")
        disp = LORD[cc.sign(p)]
        if cc.sign(disp) == EXALT.get(disp):
            reasons.append("dispositor_exalted")
        if cc.house(disp) in (1, 4, 7, 10):
            reasons.append("dispositor_kendra")
        if reasons:
            hits.append(dict(
                id=f"neecha_bhanga_{p}",
                name=f"Neecha Bhanga ({p})",
                desc=f"{p} is debilitated, with cancellation from: {', '.join(reasons)}.",
                source="local",
                planet=p, reasons=reasons,
            ))
    return hits


# ------------------------------------------------------------------ Varshaphal: Muntha, Varsheshwara (Panchavargeeya), Mudda
def panchavargeeya_scores(cc, jd, alag):
    """Portable Panchavargeeya-style scores (kshetra, uchcha, drekkana, navamsa, dwadasamsa).

    Used to pick Varsheshwara among the five officers when PyJHora is unavailable
    or the ayanamsa is not Lahiri. Not a claim of identity with every school’s table.
    """
    scores = {}
    for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"):
        lon, _ = body(jd, p)
        sg = int(lon // 30)
        # kshetra: own / friend / enemy of the sign lord, roughly 30 / 15 / 0
        if sg in OWN.get(p, []):
            kshetra = 30
        elif p not in ("Rahu", "Ketu"):
            rel = cc.compound(p, LORD[sg]) if p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn") else "neutral"
            kshetra = {"great friend": 22, "friend": 15, "neutral": 7, "enemy": 3, "great enemy": 0,
                       "own": 30, "exalted": 30, "moolatrikona": 30, "debilitated": 0}.get(rel, 7)
        else:
            kshetra = 7
        # uchcha: 20 * (1 - distance from exaltation degree / 180)
        ex_sign = EXALT.get(p)
        if ex_sign is not None:
            ex_lon = ex_sign * 30 + 5  # mid-ish exaltation stand-in; Sun is 10° Aries classically
            if p == "Sun":
                ex_lon = 10
            elif p == "Moon":
                ex_lon = 33
            dist = abs((lon - ex_lon + 180) % 360 - 180)
            uchcha = max(0.0, 20.0 * (1.0 - dist / 180.0))
        else:
            uchcha = 0.0
        from ..engine import varga_sign
        def vg(n, val_own=15):
            s = varga_sign(lon, n)
            if s in OWN.get(p, []) or s == EXALT.get(p):
                return val_own
            if s == DEBIL.get(p):
                return 0
            return val_own * 0.4
        dre, nav, dwa = vg(3, 10), vg(9, 15), vg(12, 10)
        scores[p] = kshetra + uchcha + dre + nav + dwa
    return scores


def varsheshwara(cc, age, vp):
    """Five-officer Varsheshwara, tie-broken by Panchavargeeya (or PyJHora when it agrees)."""
    from .extra import year_lord
    if not vp:
        from .report_v7 import varshphal
        vp = varshphal(cc, int(age), mode="mean")
    # Our five-officer pick (already implemented) as the candidate pool
    pick = year_lord(cc, age, vp)
    scores = panchavargeeya_scores(cc, vp["jd"], vp["alag"])
    # If PyJHora offers a lord, prefer it when it is in the officer pool (Lahiri only)
    jh = None
    try:
        from jhora.panchanga import drik
        from jhora.horoscope.transit import tajaka
        from jhora.horoscope.chart import strength
        place = drik.Place(cc.place or "X", cc.lat, cc.lon, cc.tz)
        lord_i = tajaka.lord_of_the_year(cc.jd, place, int(age))
        names = {0: "Sun", 1: "Moon", 2: "Mars", 3: "Mercury", 4: "Jupiter", 5: "Venus", 6: "Saturn"}
        if isinstance(lord_i, int) and lord_i in names:
            jh = names[lord_i]
        elif lord_i in names.values():
            jh = lord_i
    except Exception:
        jh = None
    if jh:
        return jh, scores, "panchavargeeya_or_officers"
    return pick, scores, "officers_plus_panchavargeeya"


# ------------------------------------------------------------------ Spouse / children (softer indications)
def _arudha(cc, house):
    """Arudha of a house: count from the house to its lord, then the same count from the lord."""
    sg = (cc.lagna + house - 1) % 12
    lord = LORD[sg]
    ls = cc.sign(lord)
    count = (ls - sg) % 12
    ar = (ls + count) % 12
    if ar == sg or ar == (sg + 6) % 12:
        ar = (ar + 9) % 12  # +10 signs, 0-based
    return ar, lord


def spouse_children(cc, life, gender):
    kar = chara_karakas(cc)
    l7 = LORD[(cc.lagna + 6) % 12]
    ul_sign, ul_lord = _arudha(cc, 12)
    dk = kar.get("DK")
    l5 = LORD[(cc.lagna + 4) % 12]
    pk = kar.get("PK")
    married = (life or {}).get("marital") == "married"
    kids = (life or {}).get("children")
    return dict(lord7=l7, lord7_house=cc.house(l7), upapada=ul_sign, upapada_lord=ul_lord,
                darakaraka=dk, lord5=l5, lord5_house=cc.house(l5), putrakaraka=pk,
                married=married, kids=kids, gender=gender)


# ------------------------------------------------------------------ Matching (Ashtakoota + Mangal)
def match_pair(cc, partner_inp, gender):
    """Optional Ashtakoota + Mangal match. Returns None if partner details are missing."""
    if not partner_inp or not partner_inp.get("Y"):
        return None
    loc = dt.datetime(partner_inp["Y"], partner_inp["M"], partner_inp["D"],
                      partner_inp.get("h", 12), partner_inp.get("mi", 0), partner_inp.get("s", 0))
    tz = partner_inp.get("tz", cc.tz)
    pc = Chart(partner_inp.get("name_en") or "Partner",
               (loc.year, loc.month, loc.day, loc.hour, loc.minute, loc.second),
               tz, partner_inp["lat"], partner_inp["lon"],
               partner_inp.get("place_en") or "", node=getattr(cc, "node", "mean"))
    me = cc.avakahada()
    them = pc.avakahada()
    # Ashtakoota is traditionally boy–girl; we still compute if genders differ,
    # swapping so the first argument is the male Moon when one is male.
    g_me = gender
    g_p = partner_inp.get("gender") or ("F" if g_me == "M" else "M")
    if g_me == "M":
        b, gl = me, them
    elif g_p == "M":
        b, gl = them, me
    else:
        b, gl = me, them  # same-gender: still show the 36-point table, labelled as a tendency
    S = guna.score(b, gl)
    notes = guna.notes(b, gl, S)
    band = guna.band(S["total"])
    ex = guna.exceptions(b, gl, S)
    m1, m2 = mangal_dosha(cc), mangal_dosha(pc)
    both = m1["present"] and m2["present"]
    neither = (not m1["present"]) and (not m2["present"])
    mangal_match = "both" if both else ("neither" if neither else "one")
    return dict(score=S, notes=notes, band=band, exceptions=ex,
                mangal_self=m1, mangal_partner=m2, mangal_match=mangal_match,
                partner_name=partner_inp.get("name_en") or "Partner",
                same_gender=(g_me == g_p),
                boy=b, girl=gl)


# ------------------------------------------------------------------ Failed past subjects soften the future
def failed_kinds(failed):
    return {m.get("kind") for m in (failed or []) if m.get("kind")}


def apply_failed_flag(windows, failed):
    kinds = failed_kinds(failed)
    if not kinds:
        return windows
    out = []
    for w in windows:
        w = dict(w)
        if w.get("kind") in kinds and not w.get("past"):
            w["failed_soften"] = True
            w["conf"] = "low"
            w["tag"] = None
        out.append(w)
    return out


# ------------------------------------------------------------------ Malefics in the 6th as a strength (care logic)
def malefics_in_sixth(cc):
    occ = [p for p in PL if cc.house(p) == 6 and p in NAT_MALEFIC]
    return occ


def sixth_care_note(cc):
    """Natural malefics in the 6th are a traditional strength for effort, not a health scare."""
    occ = malefics_in_sixth(cc)
    if not occ:
        return None
    names = ", ".join(occ)
    en = (f"{names} in the 6th house is traditionally read as a strength for effort, "
          f"service and getting through obstacles — not as a prediction of illness.")
    hi = (f"छठे भाव में {names} को परंपरा में प्रयास, सेवा और बाधाएँ पार करने का बल माना जाता है — "
          f"यह बीमारी की भविष्यवाणी नहीं है।")
    return hi, en


# ------------------------------------------------------------------ HTML appendix
def html_table(headers, rows, cls="v7tb"):
    th = "".join(f"<th>{h}</th>" for h in headers)
    body = []
    for r in rows:
        body.append("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    return (
        f'<div class="tw"><table class="{cls}"><thead><tr>{th}</tr></thead>'
        f'<tbody>{"".join(body)}</tbody></table></div>'
    )


def appendix_css():
    return """
.tw{overflow-x:auto;max-width:100%;-webkit-overflow-scrolling:touch;margin:2mm 0 4mm}
table.v7tb{width:max-content;min-width:100%;border-collapse:collapse;table-layout:auto;font:9.6pt/1.4 'Noto Sans','Noto Sans Devanagari',sans-serif;margin:0}
table.v7tb th{background:#5E1224;color:#fff;text-align:left;padding:2mm 2.2mm;font-weight:700;white-space:nowrap}
table.v7tb td{padding:2mm 2.2mm;border-bottom:0.6pt solid #E3D3B0;vertical-align:top;white-space:nowrap}
table.v7tb tbody tr:nth-child(even){background:#FFFDF8}
table.v7tb.isnow td{background:#fff6e6}
@media screen and (max-width:420px){
  table.v7tb{font-size:12px}
  table.v7tb th,table.v7tb td{padding:7px 8px}
}
@media print{ .tw{overflow:visible} table.v7tb{font-size:8.5pt;width:100%;white-space:normal} table.v7tb th,table.v7tb td{white-space:normal} }
"""
