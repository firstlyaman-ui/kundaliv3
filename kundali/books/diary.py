"""Life Diary: the shared chart reading in everyday language.

No second scoring system, inferred past events, or promises of future events.
The two essential birth charts precede the reading. Technical evidence is
confined to a separate appendix. The preview never renders private interpretations
or period windows.
"""
import datetime as dt
import html
from . import diary_text as D
from .style import page

CSS = """<style>
.dy .cover{min-height:0;display:block;padding:6mm 4mm;margin:0 0 4mm}
.dy .cover h1{font-size:29pt;margin:2mm 0}
.dy .cover .meta{margin-top:1mm}
.dy .cover .line{max-width:110mm;margin:2mm auto 0}
.dy #janma{margin-bottom:3mm}
.dy #janma h2.h{font-size:var(--f-h3);margin-bottom:1mm;padding-bottom:1mm}
.dy .intro{font-size:var(--f-h3);line-height:1.55}
.dy .chapter{margin-top:8mm}
.dy .chapter h2.h{font-size:var(--f-h1);line-height:1.3}
.dy .chapno{font-size:var(--f-cap);letter-spacing:.09em;color:var(--muted);font-weight:700;margin-bottom:2mm}
.dy .chapter p{line-height:1.65;margin:0 0 3.2mm}
.dy .lead{font-family:var(--serif);font-size:var(--f-h3);line-height:1.5;margin-bottom:4mm}
.dy .date{font-weight:600;color:var(--muted);font-size:var(--f-cap)}
.dy .period{margin:0 0 3mm}
.dy .appendix{border-top:2px solid var(--line)}
.dy .appendix details{margin:3mm 0}
.dy .appendix summary{cursor:pointer;padding:2mm 0;color:var(--acc);font-weight:600}
.dy .appendix p{font-size:var(--f-body)}
.dy{overflow-wrap:anywhere}
@media(max-width:640px){.dy .cover h1{font-size:28pt}.dy .chapter h2.h{font-size:19pt}}
@media print{.dy .cover{min-height:0;break-after:auto;page-break-after:auto;break-inside:avoid;padding:3mm 0;margin:0 0 3mm}.dy .cover h1{font-size:24pt;margin:1mm 0}.dy .cover .who{font-size:13pt}.dy .cover .meta,.dy .cover .line{font-size:10pt;margin:1mm auto 0}.dy #janma{margin:0 0 2mm}.dy #janma p{margin:0 0 1mm}.dy .appendix details,.dy .appendix .screen-only{display:none!important}.dy .appendix h2{break-after:avoid}.dy .chapter h2,.dy .chapno{break-after:avoid}.dy .period p{break-inside:avoid}.dy .period h3{break-after:avoid}.dy .chapter p{orphans:3;widows:3}}
</style>"""

def _x(value):
    return html.escape(str(value), quote=True)

def _date(value):
    return value.date() if isinstance(value, dt.datetime) else value

def _overlap(a, b, c, d):
    return _date(a) < _date(d) and _date(c) < _date(b)

def _pair(value):
    if isinstance(value, str):
        return (value, value)
    return value

def outlook_years(E, now):
    return [y for y in (E.get("years") or []) if _date(y["end"]) > _date(now)][:10]


def topic_periods(topics, now, child=False, years=None):
    """The exact report periods shared by the written report and its calendar."""
    if child:
        return {}
    return {k: sorted((p for p in (v.get("periods") or [])
                       if _date(p["end"]) > _date(now)
                       and _date(p["start"]) < _date(p["end"])
                       and (years is None or any(_overlap(y["start"],y["end"],p["start"],p["end"]) for y in years))),
                      key=lambda p: (_date(p["start"]), _date(p["end"]))) for k,v in topics.items()}


def prepare_topics(F, now, marital_status=None):
    from .plain_reading import plain_topic
    order = D.CHILD_ORDER if getattr(F, "child", False) else D.ADULT_ORDER
    return {k: plain_topic(F,k,now,marital_status=marital_status) for k in order}


def period_groups(periods):
    """Group identical bilingual readings and exact intervals across subjects."""
    grouped = {}
    for key, rows in periods.items():
        for item in rows:
            interval = (item["start"], item["end"])
            words = tuple(item["text"])
            keys = grouped.setdefault(interval, {}).setdefault(words, [])
            if key not in keys:
                keys.append(key)
    return sorted(grouped.items())


def calendar(topics, now, child=False, years=None, marital_status="unspecified"):
    """A date-only reflection calendar, never a new set of event predictions."""
    import hashlib
    from ..v7.extra import ics_escape
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Kedia Labs//Life Diary//EN",
             "CALSCALE:GREGORIAN", "X-WR-CALNAME:Life Diary reflection periods"]
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for (first,last), readings in period_groups(topic_periods(topics, now, child, years)):
        start, end = _date(first), _date(last)
        # DATE DTEND is exclusive; include the end date as written in the
        # report, without implying an event on that date.
        a, b = start.strftime("%Y%m%d"), (end+dt.timedelta(days=1)).strftime("%Y%m%d")
        for words, keys in readings.items():
            desc = f"{start.isoformat()} to {end.isoformat()}. {words[1]} Traditional reading for reflection; not an event forecast."
            subject = ", ".join(D.title(key,child,marital_status)[1] for key in keys)
            digest = hashlib.sha256(f"{'|'.join(keys)}|{a}|{b}|{desc}".encode()).hexdigest()[:24]
            lines.extend(["BEGIN:VEVENT",f"UID:{digest}@kedialabs.com",f"DTSTAMP:{stamp}",
                          f"DTSTART;VALUE=DATE:{a}",f"DTEND;VALUE=DATE:{b}",
                          "SUMMARY:"+ics_escape(subject),"DESCRIPTION:"+ics_escape(desc),
                          "TRANSP:TRANSPARENT","END:VEVENT"])
    lines.append("END:VCALENDAR")
    def fold(line):
        out, chunk = [], ""
        for char in line:
            if len((chunk+char).encode()) > 75:
                out.append(chunk); chunk = " "
            chunk += char
        out.append(chunk)
        return "\r\n".join(out)
    return "\r\n".join(fold(line) for line in lines)+"\r\n"


def render(inp, L, now, E, F, R=None, *, preview=False, topics=None):
    from ..v7.report_v7 import Lang
    from ..disclaimer import DISC_EN, DISC_HI
    from ..trust import settings_html, sensitivity, sensitivity_text, boundary_note
    from ..combined.birth_charts import render_birth_charts, BIRTH_CHART_CSS

    hl = L == "hl"
    lg = Lang("hi" if hl else L)
    HI, EN = Lang("hi"), Lang("en")
    def T(hi, en): return lg.t(_x(hi), _x(en))
    def P(hi, en): return lg.p(_x(hi), _x(en))
    def label(pair): return T(*pair)
    def para(pair, cls=""):
        if not pair: return ""
        hi, en = _pair(pair)
        return f'<p class="{cls}">{P(hi,en)}</p>' if cls else f'<p>{P(hi,en)}</p>'
    def heading(id_, title, content, n=None):
        chap = f'<div class="chapno">{T("अध्याय", "Chapter")} {n}</div>' if n is not None else ""
        return f'<section class="sec chapter" id="{id_}">{chap}<h2 class="h">{label(title)}</h2>{content}</section>'
    def datepair(a, b):
        return (f"{HI.d(a)} से {HI.d(b)}", f"{EN.d(a)} to {EN.d(b)}")
    birth = E["birth"]
    now = E.get("now") or now
    child = bool(getattr(F, "child", False))
    order = D.CHILD_ORDER if child else D.ADULT_ORDER
    marital_status = "unspecified" if child else (inp.get("marital_status") or getattr(F,"marital_status","unspecified"))
    titles = {k: D.title(k,child,marital_status) for k in order}
    nm_en = inp["name_en"]
    nm_hi = inp.get("name_hi") or nm_en
    name = T(nm_hi, nm_en)
    place = inp.get("place_short_en") or inp.get("place_en", "")
    place_hi = inp.get("place_short_hi") or inp.get("place_hi") or place
    title = ("जीवन-डायरी", "Life Diary")
    cover = (f'<div class="cover"><div class="brand">Kedia Labs · Kundali</div>'
             f'<h1>{label(title)}</h1><div class="who">{name}</div><div class="meta">'
             f'{lg.d(birth)} · {birth:%H:%M} · {T(place_hi,place)}</div>'
             + para(("अपने आप और जीवन के अलग-अलग पहलुओं को सरल शब्दों में समझें।",
                     "Understand yourself and the different parts of your life in plain words."),"line") + "</div>")
    intro = (para(("यह पारंपरिक ज्योतिष के अनुसार एक व्यक्तिगत व्याख्या है, भविष्य की गारंटी नहीं। इसमें पहले जीवन से जुड़ी बातों का सरल अर्थ दिया गया है। ज्योतिष की गणना जानने की जरूरत नहीं है।",
                   "This is a personal reading in the tradition of Jyotish, not a guarantee about your future. It explains what each subject means in everyday life. You do not need to know how to read a chart."),"intro")
             + (para(("बच्चे की रुचियाँ और ज़रूरतें समय के साथ बदलती हैं। यह किताब परिवार को सोचने का एक सांस्कृतिक तरीका देती है, बच्चे की क्षमता या भविष्य तय नहीं करती।",
                      "This age-appropriate reading offers a cultural perspective for caregivers. A child's interests and needs change over time; this reading does not define their abilities or future."))
                if child else para(("जहाँ अलग-अलग संकेत मिलते हैं, वहाँ बात को साफ़-साफ़ रखा गया है। किसी घटना की सटीक तारीख़ या नतीजे का दावा नहीं है। अपनी परिस्थितियों और वास्तविक जानकारी को प्राथमिकता दें।",
                                   "Where the reading is mixed, it says so plainly. It does not claim exact event dates or outcomes. Give your actual circumstances and reliable information priority."))))
    intro = f'<div class="sec" id="glance"><h2 class="h">{T("इस डायरी को कैसे पढ़ें", "How to read your diary")}</h2>{intro}</div>'
    janma = f'<div class="sec" id="janma"><h2 class="h">{T("जन्म विवरण", "Birth details")}</h2>'
    janma += f'<p><b>{name}</b> · {lg.d(birth)}, {birth:%H:%M:%S} · {T(place_hi,place)}</p>'
    janma += para(("जन्म-समय में बदलाव से व्याख्या बदल सकती है।", "A different birth time can change the reading."))
    if (E.get("rect") or {}).get("offset"):
        janma += para((f"जन्म समय में किए गए समायोजन के बाद {E['used']:%H:%M} लिया गया है। यह अनुमान है, प्रमाण नहीं।",
                       f"The adjusted birth time is {E['used']:%H:%M}. This adjustment is an estimate, not verification."))
    janma += "</div>"
    def document(body):
        out = page(T(f"{nm_hi} · जीवन-डायरी",f"{nm_en} · Life Diary"),CSS+'<style>'+BIRTH_CHART_CSS+'</style><div class="dy">'+body+'</div>',"en" if L in ("en","hl") else "hi")
        if hl:
            from ..builder import html_to_hinglish
            return html_to_hinglish(out).replace("daॉktar", "doctor").replace("Daॉktar", "Doctor")
        return out
    if preview:
        return document(cover+intro+janma)

    charts = render_birth_charts(F.c, "en" if hl else L, child=child)
    topics = prepare_topics(F, now, marital_status) if topics is None else topics
    # A single set of dates drives the topical chapters and the year-by-year
    # view. Do not compute independent confidence labels or use old predictions.
    years = outlook_years(E, now)
    periods = topic_periods(topics, now, child, years)
    chapter_items = []
    seen_body = set()
    for k in order:
        v = topics[k]
        b = para(v["conclusion"], "lead")
        seen = {tuple(_pair(v["conclusion"]))}
        for p in v.get("body") or []:
            pair = tuple(_pair(p))
            if pair not in seen and pair not in seen_body:
                b += para(p)
                seen.add(pair)
                seen_body.add(pair)
        chapter_items.append((k,titles[k],b))

    # Print each exact period once rather than repeating it under several
    # chapters or every calendar year it crosses. Within the ten astrological
    # years, dates come from the same period collection as the calendar.
    year_blocks = []
    if child:
        year_intro = para(("बचपन में अगले वर्षों की घटनाओं की भविष्यवाणी करना सही नहीं है। बच्चे की रुचियाँ और ज़रूरतें बदलती हैं। इस पढ़ाई को उसके वर्तमान स्वभाव को समझने के लिए रखें।",
                           "It is not appropriate to forecast childhood events. A child's interests and needs change. Use the reading to understand the child's current temperament, not to define their future."))
    else:
        year_intro = para(("आगे के दस ज्योतिषीय वर्षों में जिन समय-खंडों से जीवन के विषय जुड़े हैं, उन्हें तारीख़ के क्रम में नीचे दिया है। अवधि की सीमा जन्म-समय की गणना पर आधारित है; किसी घटना की पक्की तारीख़ नहीं है। यदि कोई अवधि आज से पहले शुरू हुई थी या समयरेखा के बाद समाप्त होगी, उसकी पूरी तारीख़ें ही दी हैं।",
                           "The periods associated with life themes over the next ten astrological years are listed in date order below. The period boundaries come from the birth-time calculation, not guaranteed dates of events. A period already in progress or extending beyond the timeline retains its full start and end dates."))
        grouped = period_groups(periods)
        for (start,end), readings in grouped:
            bits = []
            for words, keys in readings.items():
                head = (", ".join(titles[k][0] for k in keys), ", ".join(titles[k][1] for k in keys))
                bits.append(f'<p><b>{label(head)}: </b>{P(*words)}</p>')
            from .plain_reading import period_age_pair
            age = label(period_age_pair(birth,start,end))
            year_blocks.append(f'<div class="period"><h3 class="date">{label(datepair(start,end))} · {age}</h3>{"".join(bits)}</div>')
        if not grouped:
            year_blocks.append(para(("इस गणना में आगे के लिए अलग विषय तय करने के पर्याप्त संकेत नहीं हैं।",
                                     "The available calculation does not identify distinct themes for the years ahead.")))
    if years:
        year_intro += para(datepair(max(_date(years[0]["start"]),_date(now)),_date(years[-1]["end"])),"date")
    if any(periods.values()):
        year_blocks.append(f'<p><a class="icsbtn" href="#" data-kv3="ics">{T("इन अवधियों को कैलेंडर में रखें","Keep these periods in your calendar")}</a></p>')
    chapter_items.append(("years",("अगले दस वर्षों की समयरेखा","Your next ten years"),year_intro+"".join(year_blocks)))

    # Separate verification appendix: no astrological jargon in the narrative.
    appendix = para(("व्याख्या के ज्योतिषीय आधार नीचे खोलकर देख सकते हैं। ये केवल ऑनलाइन संस्करण में हैं; छपी डायरी में गणना की जानकारी रखी गई है।",
                     "You can open the individual chart reasons below in the online version. Only the calculation settings are kept in the printed diary."),"screen-only")
    for k,v in topics.items():
        trace = list(v.get("trace") or [])
        if trace:
            appendix += f'<details><summary>{label(titles[k])}</summary>{"".join(para(p) for p in trace)}</details>'
    appendix += f'<h3>{T("गणना की सेटिंग","Calculation settings")}</h3>'
    # Trust helpers generate their own HTML using static labels.
    appendix += settings_html(F.c,T,P,E.get("opts"))
    for note in (boundary_note(F.c), sensitivity_text(sensitivity(F.c))):
        if note:
            appendix += para(note)
    appendix += para((DISC_HI.replace("<b>","").replace("</b>",""),DISC_EN.replace("<b>","").replace("</b>","")),"small")
    appendix = f'<section class="sec appendix" id="method"><h2 class="h">{T("गणना की जानकारी","Calculation notes")}</h2>{appendix}</section>'
    chapters = ''.join(heading(k,t,b,i) for i,(k,t,b) in enumerate(chapter_items,1))
    return document(cover+janma+charts+intro+chapters+appendix)
