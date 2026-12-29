"""Single chart-first reading with independently checkable astronomical inputs.

Every report section is newly composed from the final computed Facts. No language
model, questionnaire, numerology, inferred biography, or birth-time rectification.
The legacy report builders/entitlement paths are deliberately retained separately.
"""
from datetime import datetime, timedelta, timezone
from html import escape
from types import SimpleNamespace
from math import floor
from .style import CSS, face_css
from ..engine import PL, PL_HI, AB, AB_HI, SIGNS, SIGNS_HI, NAK, NAK_HI, LORD, DIG_HI, nak_of, to_local
from ..v7.tech import calc_context
from ..trust import boundary_note, sensitivity, sensitivity_text
from ..snapshot import from_facts

def esc(value):
    return escape(str(value), quote=True)

class L:
    def __init__(self, lang):
        self.lang = lang
    def t(self, en, hi, hl=None):
        if self.lang == "en":
            return esc(en)
        if self.lang == "hi":
            return esc(hi)
        if self.lang == "hl":
            if hl is None:
                from ..v7.authentic import hi_to_hinglish
                hl = hi_to_hinglish(hi)
            return esc(hl)
        return esc(en) + (f'<span class="bi" lang="hi">{esc(hi)}</span>' if en != hi else "")
    def planet(self, p):
        en = "Ascendant" if p == "Asc" else p
        hi = PL_HI[p]
        return self.t(en, hi, "Lagna" if p == "Asc" else p)
    def sign(self, s):
        return self.t(SIGNS[s], SIGNS_HI[s], SIGNS[s])
    def star(self, n):
        return self.t(NAK[n], NAK_HI[n], NAK[n])
    def dig(self, key):
        return self.t(key.title(), DIG_HI.get(key,key), key)
    def date(self, d):
        return '<span class="numeric">'+esc(d.strftime("%d-%m-%Y"))+'</span>'
    def instant(self,d):
        return '<span class="numeric">'+esc(d.strftime("%d-%m-%Y %H:%M:%S"))+'</span>'
    def pair(self, pair):
        return self.t(pair[1], pair[0])

def render_text(value,lang):
    if lang=="bi" and "\n" in value:
        en,hi=value.split("\n",1)
        return esc(en)+f'<span class="bi" lang="hi">{esc(hi)}</span>'
    return esc(value)

def in_sign(deg):
    # Truncate to arcseconds within the actual sign (rounding to 30° would
    # otherwise contradict the sign in the adjacent column near a boundary).
    seconds = min(107999, floor((deg % 30) * 3600))
    return f"{seconds//3600:02d}°{seconds%3600//60:02d}′{seconds%60:02d}″"

def table(headers, rows, label, *, narrow=False, active=()):
    checked = set(active)
    hint = '<p class="tablehint"><span class="t-en">↔ Swipe table to see all columns</span><span class="t-hi" lang="hi">↔ सभी कॉलम देखने के लिए स्क्रॉल करें</span><span class="t-hl">↔ Sabhi columns dekhne ke liye swipe karein</span></p>' if not narrow or len(headers)>2 else ''
    return (hint+'<div class="tablebox'+(' narrow' if narrow else '')+(' three' if len(headers)>2 else '')+'" tabindex="0" role="region" aria-label="'+esc(label)+'"><table><thead><tr>'
            + ''.join(f'<th scope="col">{h}</th>' for h in headers)
            + '</tr></thead><tbody>'
            + ''.join(('<tr'+(' class="now"' if i in checked else '')+'><th scope="row">'+str(row[0])+'</th>'
                        + ''.join(f'<td>{cell}</td>' for cell in row[1:])+'</tr>') for i,row in enumerate(rows))
            + '</tbody></table></div>')

def fact(label,value):
    return f'<div class="fact"><dt>{label}</dt><dd>{value}</dd></div>'

def section(n,id,title,body):
    return f'<section class="section" id="{id}"><header class="sectionhead"><span class="number">{n:02d}</span><h2>{title}</h2></header>{body}</section>'

def panel(label,text):
    return f'<aside class="panel"><div class="label">{label}</div><p>{text}</p></aside>'

def chart(c, local, n=1):
    """A fresh, sign-fixed South Indian chart; sign grid order is explicit.
    D1 and divisional sign/house tables give the same placements in text.
    """
    cells={11:(0,0),0:(1,0),1:(2,0),2:(3,0),3:(3,1),4:(3,2),5:(3,3),
           6:(2,3),7:(1,3),8:(0,3),9:(0,2),10:(0,1)}
    from collections import defaultdict
    planets=defaultdict(list)
    for p in ["Asc",*PL]:
        planets[c.varga(p,n)].append((AB_HI if local.lang=="hi" else AB)[p])
    asc=c.varga("Asc",n)
    caption=local.t("D1 · Birth chart" if n==1 else f"D{n} · Divisional chart",
                    "D1 · जन्म कुंडली" if n==1 else f"D{n} · वर्ग कुंडली",
                    "D1 · Janma kundali" if n==1 else f"D{n} · Varga kundali")
    title="; ".join(f"{SIGNS[s]}: {', '.join(planets[s])}" for s in range(12))
    svg=f'<svg viewBox="0 0 360 360" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
    for s,(col,row) in cells.items():
        x,y=col*90,row*90
        svg+=f'<rect x="{x+1}" y="{y+1}" width="88" height="88" rx="3" fill="{"#dce9ea" if s==asc else "#f7f9f9"}" stroke="#cad5da" />'
        sign_label = SIGNS_HI[s] if local.lang=="hi" else SIGNS[s][:3]
        svg+=f'<text x="{x+7}" y="{y+18}" fill="#45606c" font-size="12" font-weight="700">{esc(sign_label)}</text>'
        svg+=f'<text x="{x+81}" y="{y+18}" fill="#45606c" font-size="10" text-anchor="end">{(s-asc)%12+1}</text>'
        labels=planets[s]
        for i in range(0,len(labels),3):
            svg+=f'<text x="{x+45}" y="{y+39+i//3*16}" fill="#152c3a" text-anchor="middle" font-size="{11 if len(labels)>6 else 13}" font-weight="700">{esc(" ".join(labels[i:i+3]))}</text>'
    svg+=f'<text x="180" y="169" fill="#152c3a" font-size="28" font-weight="700" text-anchor="middle">D{n}</text>'
    svg+=f'<text x="180" y="192" fill="#45606c" font-size="11" text-anchor="middle">{esc(SIGNS_HI[asc] if local.lang=="hi" else SIGNS[asc])}</text></svg>'
    leg=local.t("Fixed-sign chart; corner number = house. Shaded square = ascendant. Full planet names and degrees follow.",
                "स्थिर राशि कुंडली; कोने की संख्या भाव है। रंगीन खंड लग्न है। ग्रहों के पूरे नाम और अंश आगे हैं।",
                "Fixed-sign kundali; corner ka number bhav hai. Rang wala khana Lagna hai. Grahon ke naam aur degrees aage hain.")
    return f'<figure class="chart"><figcaption>{caption}</figcaption>{svg}<div class="chartlegend">{leg}</div></figure>'

def settings(F,inp,l,snap):
    c=F.c; options=c.options
    zone=timezone(timedelta(seconds=snap.chart.offset_seconds))
    utc=c.local.replace(tzinfo=zone).astimezone(timezone.utc)
    localtime=c.local.strftime("%d-%m-%Y · %H:%M:%S")
    names={"lahiri":"Lahiri","kp":"Krishnamurti (KP)","raman":"Raman"}
    year={"sidereal":l.t("True sidereal year","सत्य नाक्षत्र वर्ष","True sidereal year"),"mean365":l.t("365.25-day year","365.25 दिन का वर्ष","365.25-day year"),"360":l.t("360-day year","360 दिन का वर्ष","360-day year")}
    ofs=snap.chart.offset_seconds; a=abs(ofs); off=f"UTC{'+' if ofs>=0 else '-'}{a//3600:02d}:{a%3600//60:02d}"+(f":{a%60:02d}" if a%60 else "")
    rows=[
      (l.t("Local birth time","स्थानीय जन्म समय","Janm ka local samay"),esc(localtime)),
      (l.t("Birth time in UTC","UTC जन्म समय","UTC janm samay"),esc(utc.strftime("%d-%m-%Y %H:%M:%S UTC"))),
      (l.t("Birthplace","जन्म स्थान","Janm sthan"),l.t(inp["place_en"],inp.get("place_hi") or inp["place_en"],inp["place_en"])),
      (l.t("Coordinates","निर्देशांक","Latitude / longitude"),esc(f"{c.lat:.6f}°, {c.lon:.6f}°")),
      (l.t("Resolved birth offset","जन्म का समय क्षेत्र","Janm ka time offset"),esc(off)),
      (l.t("Zodiac / ayanamsa","राशि पद्धति / अयनांश","Zodiac / ayanamsa"),esc(f"{names.get(options['ayanamsa'],options['ayanamsa'])} · {c.ayan:.6f}°")+' · '+l.t("sidereal, nutation included","नाक्षत्र, न्यूटेशन सहित","Sidereal, nutation included")),
      (l.t("House system","भाव पद्धति","Bhav system"),l.t("Whole sign","पूर्ण राशि","Whole-sign")),
      (l.t("Lunar nodes","चंद्र नोड","Rahu-Ketu node"),l.t("Mean" if options["node"]=="mean" else "True","मध्यम" if options["node"]=="mean" else "सत्य","Mean" if options["node"]=="mean" else "True")),
      (l.t("Vimshottari convention","विंशोत्तरी वर्ष","Vimshottari year"),year[options["year"]]),
      (l.t("Calculation source","गणना स्रोत","Calculation source"),esc("Swiss Ephemeris "+snap.chart.swiss_version)),
      (l.t("Chart ID","कुंडली पहचान","Chart ID"),f'<span class="numeric">{esc(snap.snapshot_id[:20])}</span>'),
    ]
    return table([l.t("Input / method","विवरण / पद्धति","Input / method"),l.t("Value","मान","Value")],rows,"Birth data and calculation method",narrow=True)

def period_rows(F,snap):
    # The snapshot defines contiguous half-open intervals. The calendar,
    # displayed current interval, and period tables use this same timeline.
    zone=timezone(timedelta(seconds=snap.chart.offset_seconds))
    return [(p.mahadasha,p.antardasha,p.start.astimezone(zone).replace(tzinfo=None),
             p.end_exclusive.astimezone(zone).replace(tzinfo=None)) for p in snap.chart.periods]

def period_cell(l,md,ad):
    return l.planet(md)+" / "+l.planet(ad)

def dasha_summary(F,l,rows):
    now=F.now
    current=next((r for r in rows if r[2]<=now<r[3]),None)
    nxt=next((r for r in rows if r[2]>now),None)
    def card(title,r):
        if not r:
            return f'<div class="mini"><span class="label">{title}</span><p>{l.t("Outside the calculated timeline","गणना की समय-सीमा से बाहर","Calculated timeline se bahar")}</p></div>'
        md,ad,a,b=r
        return f'<div class="mini"><div class="label">{title}</div><strong>{period_cell(l,md,ad)}</strong><p class="small">{l.instant(a)} → {l.instant(b)}</p></div>'
    return '<div class="minirow">'+card(l.t("Current major / sub-period","वर्तमान महादशा / अंतर्दशा","Abhi ki Mahadasha / Antardasha"),current)+card(l.t("Next sub-period","अगली अंतर्दशा","Agli Antardasha"),nxt)+'</div>'

def planet_rows(F,l):
    c=F.c; rows=[]
    for p in ["Asc",*PL]:
        lon=c.asc if p=="Asc" else c.pos[p]; n,pada=nak_of(lon)
        motion="—" if p=="Asc" else l.t("Retrograde","वक्री","Vakri") if c.retro(p) else l.t("Direct","मार्गी","Direct")
        dg="—" if p=="Asc" or p in ("Rahu","Ketu") else l.dig(c.dignity(p))
        rows.append((l.planet(p),l.sign(c.sign(p)),f'<span class="numeric">{esc(in_sign(lon))}</span>',str(c.house(p)),l.star(n)+f" · {pada}",motion,dg))
    return table([l.t("Body","ग्रह","Grah"),l.t("Sign","राशि","Rashi"),l.t("In sign","अंश","Degree"),l.t("House","भाव","Bhav"),l.t("Nakshatra / pada","नक्षत्र / चरण","Nakshatra / pada"),l.t("Motion","गति","Motion"),l.t("Dignity","स्थिति","Dignity")],rows,"Planetary positions")

def house_table(F,l):
    c=F.c
    rows=[]
    for h in range(1,13):
        lord=F.lord(h); occupants=F.occ(h); aspects=F.aspected_by(h)
        rows.append((str(h),l.sign((c.lagna+h-1)%12),l.planet(lord),str(c.house(lord)),
                     ", ".join(l.planet(p) for p in occupants) or "—",", ".join(l.planet(p) for p in aspects) or "—"))
    return table([l.t("House","भाव","Bhav"),l.t("Sign","राशि","Rashi"),l.t("Lord","स्वामी","Lord"),l.t("Lord in house","स्वामी किस भाव में","Lord ka bhav"),l.t("Occupants","स्थित ग्रह","Grah"),l.t("Planet aspects","ग्रह दृष्टि","Drishti")],rows,"Twelve-house evidence")

def combinations(F,l):
    c=F.c; rows=[]
    detected={
      "gajakesari":("Gajakesari","गजकेसरी"),"budhaditya":("Budhaditya","बुधादित्य"),
      "ruchaka":("Ruchaka","रुचक"),"bhadra":("Bhadra","भद्र"),"hamsa":("Hamsa","हंस"),
      "malavya":("Malavya","मालव्य"),"shasha":("Shasha","शश"),
      "chandramangala":("Chandra–Mangala","चंद्र-मंगल"),"raja":("Kendra–trikona lord link","केंद्र-त्रिकोण स्वामी संबंध"),
      "dharmakarma":("Dharma–karma lord link","धर्म-कर्म स्वामी संबंध"),"dhana":("Dhana lord link","धन योग स्वामी संबंध"),
      "parivartana":("Parivartana","परिवर्तन"),"amala":("Amala","अमल"),
    }
    for key,details in F.yogas():
        if key not in detected: continue
        en,hi=detected[key]
        if key=="gajakesari":
            why=l.t(f"Jupiter is in house {details['h']} from the Moon.","चंद्र से गुरु "+str(details["h"])+"वें भाव में है।",f"Moon se Jupiter bhav {details['h']} mein hai.")
            if not details["strong"]: why+=" · "+l.t("Condition qualified by dignity or combustion.","स्थिति या अस्त होने से शर्त जुड़ती है।","Dignity ya combustion ki seema.")
        elif key=="budhaditya":
            why=l.t("Sun and Mercury share one sign.","सूर्य और बुध एक राशि में हैं।","Sun aur Mercury ek rashi mein hain.")
            if details["combust"]:why+=" · "+l.t("Mercury is combust under the selected rule.","बुध अस्त है।","Mercury ast hai.")
        elif key=="chandramangala":
            why=l.t("Moon and Mars share a sign or oppose one another.","चंद्र और मंगल युति या परस्पर सप्तम दृष्टि में हैं।","Moon-Mars yuti ya opposition.")
        elif key=="amala":
            why=l.t("An eligible Mercury, Jupiter or Venus lies tenth from Lagna or Moon and is not combust.","लग्न या चंद्र से दशम में बुध, गुरु या शुक्र में से कोई ग्रह अस्त नहीं है।","Lagna ya Moon se dasve bhav mein yogya Mercury, Jupiter ya Venus ast nahin.")
        elif key in ("ruchaka","bhadra","hamsa","malavya","shasha"):
            why=l.planet(details["p"])+" · "+l.t("Own/exaltation sign and an angular house","स्वराशि या उच्च राशि और केंद्र भाव","Own/exaltation sign, kendra bhav")+f" {details['h']}"
        else:
            a,b=details.get("a"),details.get("b")
            why=(l.planet(a)+" / "+l.planet(b) if a and b else "")+" · "
            how=details.get("how","exch" if key=="parivartana" else "")
            why+=l.t({"conj":"Same sign","exch":"Exchange of sign lords","aspect":"Mutual opposition"}.get(how,"Detected link"),
                     {"conj":"एक राशि","exch":"राशि स्वामी परिवर्तन","aspect":"परस्पर सप्तम दृष्टि"}.get(how,"संबंध"),how or "Link")
            if "ha" in details and "hb" in details:why+=f" · {details['ha']} / {details['hb']}"
        rows.append((l.t(en,hi,en),why))
    text=l.t("These are selected rule matches, not a promise of results. Names and definitions vary between schools, and absence here does not prove absence of every yoga.",
             "ये चुने हुए नियमों के मिलान हैं, फल की गारंटी नहीं। अलग परंपराओं में नाम व नियम बदलते हैं; यहाँ न दिखना हर योग के न होने का प्रमाण नहीं।",
             "Ye kuch chune hue rules hain; phal ki guarantee nahin. Alag paramparaon ke rules badal sakte hain.")
    body=f'<p>{text}</p>'
    if rows:body+=table([l.t("Rule found","मिला नियम","Rule found"),l.t("Chart condition","कुंडली की शर्त","Chart condition")],rows,"Selected yoga conditions",narrow=True)
    else:body+=f'<p>{l.t("None of these selected conditions matched.","इन चुनी हुई शर्तों में कोई मिलान नहीं मिला।","In chune rules mein koi match nahin.")}</p>'
    if F.child:
        return body+panel(l.t("Child reading","बाल कुंडली","Bachche ki kundali"),l.t("Adult relationship and marriage labels are deliberately omitted for minors.","बालक के लिए विवाह संबंधी वयस्क निष्कर्ष जानबूझकर शामिल नहीं किए गए हैं।","Bachchon ke liye adult marriage labels nahin diye gaye."))
    from ..manglik import assess,label
    m=assess(c); cancels={"own_or_exalt":("Mars own/exaltation sign","मंगल स्वराशि या उच्च"),"house_sign":("House/sign exemption","भाव-राशि परिहार"),"jupiter":("Jupiter conjunction/aspect","गुरु युति या दृष्टि"),"moon":("Moon conjunction","चंद्र युति"),"lagna":("Cancer/Leo Lagna rule","कर्क/सिंह लग्न नियम")}
    body+=f'<h3>{l.t("Manglik check","मांगलिक जाँच","Manglik jaanch")}</h3><p>{l.t("Rule result","नियम का परिणाम","Rule result")}: <b>{l.t(label(m,"en"),label(m,"hi"),label(m,"en"))}</b>. '
    body+=l.t(f"Mars from ascendant / Moon / Venus: {m['from_lagna']} / {m['from_moon']} / {m['from_venus']}. Houses 1, 4, 7, 8, 12 trigger the rule; house 2 is counted as mild.",
              f"लग्न / चंद्र / शुक्र से मंगल: {m['from_lagna']} / {m['from_moon']} / {m['from_venus']}। भाव 1, 4, 7, 8, 12 में यह नियम लागू होता है; भाव 2 हल्का माना जाता है।",
              f"Lagna / Moon / Venus se Mars: {m['from_lagna']} / {m['from_moon']} / {m['from_venus']}. Bhav 1,4,7,8,12 rule mein; 2 halka.")+"</p>"
    if m["cancels"]:
        body+=f'<p class="rule">{l.t("Exceptions recognised by this implementation:","इस पद्धति में लागू परिहार:","Is rule ke exceptions:")} '+", ".join(l.t(*cancels[k]) for k in m["cancels"] if k in cancels)+".</p>"
    ks=F.kaalsarp(); kst=ks["type"]
    body+=f'<h3>{l.t("Node-axis check","राहु-केतु अक्ष जाँच","Rahu-Ketu axis")}</h3><p>'+l.t(
        f"All seven classical planets occupy one node arc ({kst.replace('_',' ')} by this convention)." if kst else "The seven classical planets are not all on one Rahu–Ketu arc.",
        f"सात पारंपरिक ग्रह एक राहु-केतु अर्धवृत्त में हैं ({kst} इस पद्धति में)।" if kst else "सातों पारंपरिक ग्रह एक राहु-केतु अर्धवृत्त में नहीं हैं.",
        f"Saat grah ek node arc mein hain ({kst})." if kst else "Saaton grah ek Rahu-Ketu arc mein nahin hain.")+"</p>"
    body+=f'<p class="rule">{l.t("Neither label establishes marriage success, harm, health outcomes or a need for a remedy. Interpretations are disputed.","इन नामों से विवाह की सफलता, हानि, स्वास्थ्य या उपाय की आवश्यकता तय नहीं होती। इनके फल पर मतभेद हैं।","Yeh labels shaadi ka natija, nuksan, health ya remedy zaroori hone ka saboot nahin.")}</p>'
    return body

def calendar_text(rows,F,snap):
    # Dates only; no personal details/predicted events. UTC avoids a later
    # daylight-saving assumption when the original birth offset was historical.
    zone=timezone(timedelta(seconds=snap.chart.offset_seconds))
    lines=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//Kedia Labs//Vimshottari dates//EN","CALSCALE:GREGORIAN"]
    horizon=F.now+timedelta(days=3660)
    stamp=F.now.replace(tzinfo=zone).astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for md,ad,a,b in rows:
        if not F.now<a<=horizon:continue
        start=a.replace(tzinfo=zone).astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        lines += ["BEGIN:VEVENT",f"UID:{start}-{md}-{ad}@kundali.kedialabs.com",f"DTSTAMP:{stamp}",f"DTSTART:{start}",f"SUMMARY:Calculated Vimshottari transition - {md} / {ad}","DESCRIPTION:Traditional calendar transition only. Not an event prediction.","END:VEVENT"]
    return "\r\n".join(lines+["END:VCALENDAR",""])

def timing(F,l,rows):
    cutoff=F.now+timedelta(days=3660); selected=[r for r in rows if r[3]>F.now and r[2]<cutoff]
    body=dasha_summary(F,l,rows)
    body+=f'<p>{l.t("A Mahadasha is a major interval; its Antardashas are sub-intervals. The start is inclusive and the end is exclusive. Times are expressed in the resolved birth UTC offset, not future civil daylight-saving time. These are traditional calendar calculations, not dates when life events must happen.",
                      "महादशा मुख्य अवधि और अंतर्दशा उसकी उप-अवधि है। आरंभ शामिल है, अंत नहीं। समय जन्म के तय UTC अंतर में है, भविष्य के स्थानीय घड़ी बदलाव में नहीं। ये पारंपरिक गणना की तिथियाँ हैं, घटना होने की निश्चित तिथियाँ नहीं।",
                      "Mahadasha main period aur Antardasha sub-period hai. Start included, end excluded. Samay janm ke UTC offset mein hai. Yeh paramparik dates hain, pakki ghatnaon ki dates nahin.")}</p>'
    body+=table([l.t("Dasha","दशा","Dasha"),l.t("From (local)","आरंभ","Shuru"),l.t("Until (exclusive)","अंत","End")],
      [(period_cell(l,md,ad),l.instant(a),l.instant(b)) for md,ad,a,b in selected],"Upcoming Vimshottari periods",active=[i for i,r in enumerate(selected) if r[2]<=F.now<r[3]],narrow=True)
    if selected and selected[-1][3]<cutoff:
        body+=panel(l.t("Timeline limit","समय-सीमा","Timeline limit"),l.t("The calculated Vimshottari cycle ends before the full ten-year window. No later periods have been guessed.","गणना की विंशोत्तरी अवधि दस वर्ष से पहले समाप्त होती है। आगे की दशा अनुमान से नहीं भरी गई है।","Dasha cycle poore 10 saal se pehle khatam. Aage ki dasha nahin banayi gayi."))
    body+=f'<button class="exportbtn" type="button" data-kv3="ics">{l.t("Download calculated dates (.ics)","गणना की तिथियाँ डाउनलोड (.ics)","Calculated dates download (.ics)")}</button>'
    return body

def annual(F,l,rows,recorded):
    from ..v7.report_v7 import varshphal
    c=F.c
    # Locate current solar-return year, rather than derive age from rounded days.
    approx=max(0,F.now.year-c.local.year)
    while approx>0 and varshphal(c,approx)["start"]>F.now: approx-=1
    while varshphal(c,approx+1)["start"]<=F.now: approx+=1
    yrs=[]
    for n in range(approx,approx+10):
        a=varshphal(c,n); b=varshphal(c,n+1)
        pieces=[(md,ad,max(start,a["start"]),min(end,b["start"])) for md,ad,start,end in rows if end>a["start"] and start<b["start"]]
        pieces=[x for x in pieces if x[2]<x[3]]
        period_text="<br>".join(f"{period_cell(l,md,ad)} · {l.date(start)} → {l.date(end)}" for md,ad,start,end in pieces)
        if not pieces:period_text=l.t("Outside calculated dasha timeline","दशा की गणना से बाहर","Dasha timeline se bahar")
        # The return time, not a purported Tajika prediction. Annual sign
        # and lord are real chart facts; no year-grade/forecast score.
        dat=f"{l.instant(a['start'])} → {l.instant(b['start'])}"
        annual_sign=(l.sign(a["alag"])+" · "+l.planet(a["lord"]) if recorded else l.t("Not interpreted without recorded birth time","रिकॉर्ड जन्म-समय के बिना व्याख्या नहीं","Recorded janm samay ke bina interpretation nahin"))
        yrs.append((str(n),dat,annual_sign,period_text))
    ss=F.saturn_status(); current=ss.get("cur"); kind=ss.get("kind")
    text=l.t("Sade Sati means Saturn occupies the sign before, of, or after the natal Moon. Retrograde exits may interrupt an interval. It is not a prediction of misfortune.","साढ़ेसाती में शनि जन्म चंद्र की पिछली, उसी या अगली राशि में रहता है। वक्री होकर बाहर जाने पर अवधि टूट सकती है। यह दुर्भाग्य का पूर्वानुमान नहीं।","Sade Sati: Saturn janm Moon ki pichhli, usi ya agli rashi mein. Retrograde break ho sakta hai; yeh badkismati ka prediction nahin.")
    body=f'<p>{text}</p>'
    if current:
        state=l.t("Sade Sati phase","साढ़ेसाती चरण","Sade Sati phase")+f" {kind[1]}" if kind and kind[0]=="sade" else l.t("Dhaiya-type sign relationship","ढैया प्रकार का राशि संबंध","Dhaiya-type relation") if kind else l.t("Outside these Saturn sign configurations","इन शनि राशि संबंधों से बाहर","In Saturn relations se bahar")
        body+=f'<div class="panel"><b>{state}</b><p>{l.planet("Saturn")} · {l.sign(current[0])} · {l.instant(current[1])} → {l.instant(current[2])}</p></div>'
    periods=[sp for sp in ss.get("spans",[]) if sp[1]>F.now][:4]
    if periods:
        body+=table([l.t("Sade Sati window","साढ़ेसाती अवधि","Sade Sati window"),l.t("Start","आरंभ","Start"),l.t("End","अंत","End")],
         [(str(i+1),l.instant(a),l.instant(b)) for i,(a,b) in enumerate(periods)],"Non-contiguous Saturn windows",narrow=True)
    recent=F.ingress_list(F.now,F.now+timedelta(days=366))
    body+=f'<h3>{l.t("Next 12 months · slow-planet sign changes","अगले 12 महीने · धीमे ग्रहों का राशि परिवर्तन","Agale 12 mahine · slow-planet sign changes")}</h3>'
    if recent:
      body+=table([l.t("Planet","ग्रह","Grah"),l.t("Local time","स्थानीय समय","Local time"),l.t("From → to","राशि से → में","Rashi change")],
        [(l.planet(p),l.instant(t),l.sign(a)+" → "+l.sign(b)) for p,t,a,b in recent],"Computed transit ingress",narrow=True)
    else:body+=f'<p>{l.t("No sign change in the computed list for this window.","इस अवधि में गणना सूची में राशि परिवर्तन नहीं।","Is window mein computed sign change nahin.")}</p>'
    body+=f'<h3>{l.t("10 solar-return years","10 सूर्य-वापसी वर्ष","10 solar-return years")}</h3><p class="rule">'+l.t(
     "A solar-return year begins when the Sun returns to its natal sidereal longitude and ends at the next return. It may differ from the civil birthday. Annual ascendant is computed at the birthplace. This is a calendar and chart-fact table, not a full Tajika forecast. Dasha portions are clipped to each return year.",
     "वर्ष सूर्य के जन्म नाक्षत्र अंश पर लौटने से अगली वापसी तक है। इसकी तिथि सामान्य जन्मदिन से अलग हो सकती है। वार्षिक लग्न जन्मस्थान पर निकाला गया है। यह कैलेंडर और गणना तथ्य हैं, पूरा ताजिक फलादेश नहीं। दशा का केवल उसी वर्ष का अंश दिखाया गया है।",
     "Solar return: Surya janm ke sidereal longitude par lautkar agle return tak. Civil birthday se alag ho sakta hai. Annual Lagna birthplace par hai. Yeh calendar aur chart facts hain, full Tajika prediction nahin. Dasha dates return year ke andar clipped hain.")+"</p>"
    body+=table([l.t("Age at return","वापसी आयु","Age"),l.t("Return → next return","वापसी → अगली","Returns"),l.t("Annual Lagna / lord","वार्षिक लग्न / स्वामी","Annual Lagna / lord"),l.t("Dasha within year","वर्ष की दशा","Dasha within year")],yrs,"Solar-return years",active=(0,))
    return body

def appendix(F,l,recorded):
    c=F.c
    body=f'<h3>{l.t("Divisional placements","वर्ग कुंडली की राशियाँ","Varga placements")}</h3><p class="rule">'+l.t(
     "D9 adds a traditional secondary view. Higher division ascendants are highly sensitive to birth time. The table uses the same computed planet longitudes, not a new birth-time estimate.",
     "D9 पारंपरिक सहायक दृष्टि देता है। उच्च वर्गों का लग्न जन्म-समय के प्रति बहुत संवेदनशील है। इन राशियों में वही गणना के ग्रह अंश हैं, जन्म-समय का नया अनुमान नहीं।",
     "D9 secondary traditional view hai. Higher varga Lagna janm samay par sensitive hai. Table wahi computed grah use karti hai.")+"</p>"
    divisions=(1,9,4,7,10,12,60) if recorded else (1,)
    if not recorded:
        body+=f'<p>{l.t("Fine divisional charts are withheld because the birth time was not marked as recorded.","सूक्ष्म वर्ग कुंडलियाँ नहीं दिखाई गई हैं क्योंकि जन्म-समय रिकॉर्ड से होने की पुष्टि नहीं है।","Fine varga charts nahin diye: birth time record se confirm nahin.")}</p>'
    body+=table([l.t("Body","ग्रह","Grah")]+[f"D{n}" for n in divisions],[(l.planet(p),*[l.sign(c.varga(p,n)) for n in divisions]) for p in ["Asc",*PL]],"Divisional placements")
    if recorded:body+=panel(l.t("Time sensitivity","समय की संवेदनशीलता","Time sensitivity"),l.t("D60 and similar fine divisions can change with a small clock difference even when the time is recorded. They are shown as calculations only.","D60 जैसे सूक्ष्म वर्ग रिकॉर्ड समय में भी थोड़ा अंतर होने पर बदल सकते हैं। ये केवल गणना रूप में हैं।","D60 chhote time difference se badal sakta hai. Sirf calculation dikhayi gayi hai."))
    if not F.pj.get("mismatch"):
        vals=F.pj.get("shadbala",{}).get("ratio",[])
        if len(vals)>=7:
            body+=f'<h3>{l.t("Traditional Shadbala ratios","परंपरागत षड्बल अनुपात","Traditional Shadbala ratios")}</h3><p class="rule">{l.t("Ratio against the traditional required strength. 1.00 is the convention’s reference, not a life score or probability.","परंपरागत अपेक्षित बल का अनुपात। 1.00 पद्धति का मानक है, जीवन का स्कोर या संभावना नहीं।","Traditional required strength ka ratio. 1.00 reference hai; life score nahin.")}</p>'
            body+=table([l.t("Planet","ग्रह","Grah"),l.t("Strength ratio","बल अनुपात","Strength ratio")],[(l.planet(p),esc(f"{float(v):.3f}")) for p,v in zip(PL[:7],vals)],"Shadbala ratios",narrow=True)
        sav=F.pj.get("sav")
        if sav is not None and len(sav)==12:
            body+=f'<h3>{l.t("Sarvashtakavarga","सर्वाष्टकवर्ग","Sarvashtakavarga")}</h3><p class="rule">{l.t("Traditional bindu totals by sign, not an event probability or a guarantee.","राशि अनुसार पारंपरिक बिंदु योग, घटना की संभावना या गारंटी नहीं।","Rashi-wise bindu totals; event probability nahin.")}</p>'
            body+=table([l.t("Sign","राशि","Rashi"),l.t("Bindu total","बिंदु","Bindu total")],[(l.sign(i),str(v)) for i,v in enumerate(sav)],"Sarvashtakavarga totals",narrow=True)
    else:
        body+=panel(l.t("Verification discrepancy","गणना अंतर","Calculation discrepancy"),l.t("Strength tables are withheld because the independent implementation disagreed on one or more positions.","एक या अधिक ग्रह स्थितियों में दूसरी गणना से अंतर होने पर बल तालिका नहीं दी गई।","Second implementation mein position mismatch; strength tables withheld."))
    glossary=[
      ("Lagna","लग्न","Sign rising on the eastern horizon at birth.","जन्म समय पूर्व क्षितिज पर उदित राशि।"),
      ("Rashi","राशि","A 30-degree sidereal zodiac sign; Moon rashi means the Moon’s sign.","30 अंश की राशि; चंद्र राशि में जन्म चंद्र है।"),
      ("Nakshatra / pada","नक्षत्र / चरण","One of 27 lunar segments, with four subdivisions.","27 चंद्र खंडों में से एक; हर खंड के चार चरण।"),
      ("House / lord","भाव / स्वामी","Whole-sign house and the traditional ruler of its sign.","पूर्ण राशि आधारित भाव और उस राशि का पारंपरिक स्वामी।"),
      ("Dasha","दशा","A traditional system of calculated time periods, not a guarantee of an event.","गणना की पारंपरिक समय-अवधि, घटना की गारंटी नहीं।"),
      ("Aspect","दृष्टि","A traditional sign/house relationship under the chosen rules.","चुने नियमों के अनुसार राशि या भाव का पारंपरिक संबंध।"),
    ]
    body+=f'<div class="glossary"><h3>{l.t("Glossary","शब्दावली","Glossary")}</h3>'+table([l.t("Term","शब्द","Term"),l.t("Meaning","अर्थ","Meaning")],[(l.t(a,b,a),l.t(c,d)) for a,b,c,d in glossary],"Glossary",narrow=True)+'</div>'
    return body

def partner_section(F,inp,l):
    # Keep the optional chart-to-chart feature, but refuse child marriage
    # readings and do not attach unsupported social/medical claims.
    q=inp.get("partner")
    if not q:return ""
    birth=datetime(*(q[k] for k in ("Y","M","D","h","mi")),q.get("s",0))
    if F.child or (F.now-birth).days < 18*365.2425:
        return panel(l.t("Optional matching","वैकल्पिक मिलान","Optional matching"),l.t("Marriage matching is not included for minors.","नाबालिगों के लिए विवाह मिलान शामिल नहीं है।","Minors ke liye marriage matching nahin."))
    if q.get("gender")==inp.get("gender"):
        return panel(l.t("Optional matching","वैकल्पिक मिलान","Optional matching"),l.t("The supplied Ashtakoota implementation uses traditional male/female role inputs. No points are assigned to unsupported inputs.","इस अष्टकूट पद्धति में पारंपरिक पुरुष/स्त्री भूमिकाएँ हैं। अन्य संयोजन को अंक नहीं दिए गए।","Is Ashtakoota rule mein male/female inputs hain; unsupported combination ko points nahin diye."))
    from ..compute import make_chart
    from ..guna import score,KOOTA
    pc=make_chart(q["name_en"],q["Y"],q["M"],q["D"],q["h"],q["mi"],q.get("s",0),q["tz"],q["lat"],q["lon"],q.get("place_en",""),node=F.c.node)
    b,g=(F.av,pc.avakahada()) if inp.get("gender")=="M" else (pc.avakahada(),F.av)
    val=score(b,g)
    return f'<h3>{l.t("Optional Ashtakoota comparison","वैकल्पिक अष्टकूट मिलान","Optional Ashtakoota matching")}</h3><p class="rule">{l.t("Traditional Moon nakshatra-based comparison only. Points are not a measure of consent, compatibility, health, fertility or marriage outcome.","यह चंद्र नक्षत्र पर आधारित पारंपरिक तुलना है। अंक सहमति, अनुकूलता, स्वास्थ्य, संतान या विवाह का परिणाम नहीं बताते।","Moon nakshatra based traditional comparison. Consent, compatibility, health, fertility ya shaadi ka outcome nahin.")}</p>'+table([l.t("Koota","कूट","Koota"),l.t("Points","अंक","Points"),l.t("Maximum","अधिकतम","Maximum")],[(l.t(en,hi,en),str(val[k]),str(mx)) for k,hi,en,mx in KOOTA]+[(l.t("Total","योग","Total"),str(val["total"]),"36")],"Traditional Ashtakoota points",narrow=True)

def build_unified(inp,lang,now,comp,*,preview=False,price=None,product="v6"):
    l=L(lang); c,pj,tr,F=comp
    with calc_context(c.options):
        snap=from_facts(F,inp)
        rows=period_rows(F,snap)
        return _render(inp,l,F,snap,rows,preview,price,product)

def _render(inp,l,F,snap,rows,preview,price,product):
    c=F.c
    title=l.t("Kundali • Life & Timing","कुंडली · जीवन और समय","Kundali · Life & Timing")
    disclaimer=l.t("This document combines reproducible astronomical chart calculations with traditional Jyotish interpretation. Astrology has not been shown to predict individual life outcomes reliably. It is not medical, legal, financial, psychological or relationship advice. Do not use it to replace evidence, professional advice or personal consent.",
                   "इस पत्रिका में दोहराई जा सकने वाली खगोलीय गणना और पारंपरिक ज्योतिषीय व्याख्या है। ज्योतिष से व्यक्तिगत जीवन की घटनाओं का विश्वसनीय पूर्वानुमान वैज्ञानिक रूप से स्थापित नहीं है। यह चिकित्सा, कानूनी, वित्तीय, मनोवैज्ञानिक या रिश्ते संबंधी सलाह नहीं है।",
                   "Is report mein reproducible chart calculation aur paramparik Jyotish interpretation hai. Astrology individual outcomes reliably predict karti hai, yeh scientifically established nahin. Yeh medical, legal, financial, mental health ya relationship advice nahin.")
    name=l.t(inp["name_en"],inp.get("name_hi") or inp["name_en"],inp["name_en"])
    hdr='<header class="mast"><span class="brandline">Kedia Labs · Kundali</span><span>'+l.t("Private report","निजी पत्रिका","Private report")+'</span></header>'
    hdr+=f'<div class="headline"><div class="brandline">{l.t("Vedic chart dossier","वैदिक जन्म-कुंडली","Vedic Janma Kundali")}</div><h1>{title}</h1><div class="name">{name}</div><p class="dek">{l.t("Your birth chart, the classical rules used, and the time periods they describe — in one document.","जन्म कुंडली, लागू पारंपरिक नियम और उनकी समय-अवधि एक ही पत्रिका में।","Janma chart, lagu paramparik rules aur unki time periods — ek report mein.")}</p><div class="stamp">{l.t("As of","गणना की तिथि","As of")} {l.instant(F.now)} · <span>{l.t("Dates: day–month–year","तिथियाँ: दिन–माह–वर्ष","Dates: din-mah-varsh")}</span></div></div>'
    current=next((r for r in rows if r[2]<=F.now<r[3]),None)
    facts=[(l.t("Ascendant / Lagna","लग्न","Lagna"),l.sign(c.lagna)),
       (l.t("Lagna lord","लग्न स्वामी","Lagna lord"),l.planet(F.LL)+" · "+l.t("House","भाव","Bhav")+f" {c.house(F.LL)}"),
       (l.t("Moon sign / house","चंद्र राशि / भाव","Moon rashi / bhav"),l.sign(c.sign("Moon"))+f" · {c.house('Moon')}"),
       (l.t("Moon nakshatra / pada","चंद्र नक्षत्र / चरण","Moon nakshatra / pada"),l.star(F.nak)+f" · {F.pada}"),
       (l.t("Sun sign / house","सूर्य राशि / भाव","Sun rashi / bhav"),l.sign(c.sign("Sun"))+f" · {c.house('Sun')}"),
       (l.t("Active Mahadasha / Antardasha","वर्तमान महादशा / अंतर्दशा","Current Mahadasha / Antardasha"),period_cell(l,*current[:2]) if current else l.t("Outside calculated range","गणना से बाहर","Outside calculated range"))]
    recorded=bool(inp.get("time_sure"))
    glance='<dl class="facts">'+''.join(fact(a,b) for a,b in facts)+'</dl>'
    glance+=f'<div class="charts">{chart(c,l,1)}{chart(c,l,9) if recorded else ""}</div>'
    if not recorded:
        glance+=f'<p class="rule">{l.t("D9 and finer chart diagrams are withheld because the birth time has not been marked as recorded.","D9 तथा सूक्ष्म वर्ग कुंडलियों के चित्र रोक दिए गए हैं क्योंकि जन्म-समय रिकॉर्ड से होने की पुष्टि नहीं है।","D9 aur finer chart diagrams withheld: birth time record se confirm nahin.")}</p>'
    birth=panel(l.t("Check birth data first","पहले जन्म विवरण जाँचें","Pehle janm details check karein"),l.t("The report uses exactly the resolved birth time and coordinates below. A recorded time is more reliable than an estimate; even a small difference may change a rising sign or division. No life events are used to adjust the chart.",
        "यह पत्रिका नीचे के जन्म-समय और निर्देशांक का ही उपयोग करती है। रिकॉर्ड वाला समय अनुमान से अधिक भरोसेमंद है; थोड़े अंतर से लग्न या वर्ग बदल सकता है। जीवन घटनाओं से जन्म-समय नहीं बदला गया है।",
        "Report niche diye janm samay aur coordinates use karti hai. Recorded time zyada reliable hai; chhota farq Lagna ya varga badal sakta hai. Life events se time adjust nahin kiya."))
    edge=boundary_note(c); sensitive=sensitivity_text(sensitivity(c))
    if edge:birth+=panel(l.t("Boundary warning","सीमा चेतावनी","Boundary warning"),l.pair(edge))
    if sensitive:birth+=f'<p class="rule">{l.pair(sensitive)}</p>'
    birth+=settings(F,inp,l,snap)
    if pj_mismatch:=F.pj.get("mismatch"):
        birth+=panel(l.t("Calculation discrepancy","गणना में अंतर","Calculation mismatch"),l.t("The secondary implementation differs on:","दूसरी गणना में अंतर:","Second calculation differs:")+" "+", ".join(esc(v) for v in pj_mismatch)+".")
    p=c.panchang()
    birth+=f'<h3>{l.t("Birth Panchang","जन्म पंचांग","Janm Panchang")}</h3>'+table([l.t("Element","अंग","Element"),l.t("Value","मान","Value")],[
      (l.t("Civil weekday","नागरिक वार","Civil weekday"),l.pair(p["vara"])),
      (l.t("Sunrise-based weekday","सूर्योदय आधारित वार","Sunrise weekday"),l.pair(p["jvara"])),
      (l.t("Tithi","तिथि","Tithi"),l.pair(p["tithi"][0])+" · "+l.pair(p["tithi"][1])),
      (l.t("Yoga","योग","Yoga"),l.pair(p["yoga"])),
      (l.t("Karana","करण","Karana"),l.pair(p["karana"])),
      (l.t("Sunrise (disc centre)","सूर्योदय (बिंब केंद्र)","Sunrise (disc centre)"),l.instant(to_local(p["sunrise_centre"],c.tz))),
      (l.t("Naming syllable (tradition)","नाम का अक्षर (परंपरा)","Naming syllable (tradition)"),esc(F.av["syllable"])),
    ],"Birth Panchang",narrow=True)
    names=[
      ("birth",l.t("Chart at a glance","कुंडली एक नज़र में","Kundali ek nazar mein")),
      ("reading",l.t("Life questions","जीवन के प्रश्न","Jeevan ke sawal")),
      ("positions",l.t("Planet and house evidence","ग्रह व भाव के तथ्य","Grah aur bhav ke facts")),
      ("timing",l.t("Current and upcoming dasha","वर्तमान और आगे की दशा","Abhi aur aage ki dasha")),
      ("year",l.t("Transits and solar-return years","गोचर और सूर्य-वापसी वर्ष","Gochar aur solar-return years")),
      ("yogas",l.t("Yogas and traditional rules","योग और पारंपरिक नियम","Yoga aur traditional rules")),
      ("appendix",l.t("Technical appendix","तकनीकी परिशिष्ट","Technical appendix")),
    ]
    if preview:
        # Public preview never calls the paid topic renderer or computes full
        # annual analyses. Locked content is not generated/sent to the browser.
        locked=f'<section class="unlockbox" id="kv3lock"><h2>{l.t("Read the full report","पूरी पत्रिका पढ़ें","Poori report padhein")}</h2><p>{l.t("The full report includes","पूरी पत्रिका में शामिल है","Poori report mein:")}</p><ul>'+''.join(f'<li>{t}</li>' for _,t in names[1:])+'</ul>'
        locked+=f'<button type="button" data-kv3="unlock" data-product="{esc(product)}">{l.t("Unlock full report","पूरी पत्रिका खोलें","Poori report unlock karein")}{(" · ₹"+str(price)) if price is not None else ""}</button></section>'
        body=hdr+section(1,*names[0],glance+birth)+locked
    else:
        from .interpretation import topic_readings
        readings=topic_readings(F,l.lang)
        topics=[]
        for idx,r in enumerate(readings):
            local_text=lambda value: render_text(value,l.lang)
            topics.append(f'<article class="topic" id="topic-{idx+1}"><div class="kicker">{local_text(r["title"])}</div><h3>{local_text(r["question"])}</h3><p class="answer">{local_text(r["reading"])}</p><div class="evidence"><b>{l.t("What in the chart supports this reading","कुंडली में इस व्याख्या का आधार","Chart mein iska basis")}</b><ul>'+''.join(f'<li>{local_text(v)}</li>' for v in r["evidence"])+'</ul></div><p class="limits">'+local_text(r["limitations"])+'</p></article>')
        def short_reading(r):
            if r.get("summary"): return r["summary"]
            import re
            return "\n".join(re.split(r"(?<=[.।!?])\s+",part,maxsplit=1)[0] for part in r["reading"].split("\n"))
        summary_cards=''.join(f'<li><a href="#topic-{i+1}"><b>{render_text(readings[i]["title"],l.lang)}</b></a><p>{render_text(short_reading(readings[i]),l.lang)}</p></li>' for i in range(min(4,len(readings))))
        summary=f'<div class="reader-summary"><div class="label">{l.t("Start with these chart-based observations","पहले ये कुंडली आधारित बातें पढ़ें","Pehle ye chart-based baatein padhein")}</div><ul>{summary_cards}</ul></div>'
        notice=panel(l.t("Interpretation method","व्याख्या पद्धति","Interpretation method"),l.t("This reading uses the natal whole-sign houses, their rulers, placements and classical planetary aspects. Each topic lists its chart evidence and limit. A placement does not establish that an event has happened or will happen.",
                "व्याख्या जन्म कुंडली के पूर्ण राशि भाव, स्वामी, ग्रह स्थिति और पारंपरिक ग्रह दृष्टि पर है। हर विषय में आधार और सीमा है। ग्रह स्थिति से किसी घटना का होना सिद्ध नहीं होता।",
                "Reading janm ke whole-sign bhav, swami, grah position aur traditional drishti use karti hai. Har topic mein evidence aur limit hai. Placement se event hona prove nahin hota."))
        technical=f'<p class="rule">{l.t("In-sign degrees are shown to the lower whole arcsecond so they do not round into a different sign. Rahu/Ketu are nodes and their controversial dignity labels are intentionally omitted here. Aspects use classical sign-based graha drishti without assigning special node aspects.","राशि के अंश पूरे कला-विकला तक नीचे काटे गए हैं ताकि सीमा पर दूसरी राशि न दिखे। राहु-केतु नोड हैं; विवादित बल-स्थिति यहाँ नहीं दी गई। दृष्टि में पारंपरिक ग्रह दृष्टि है, विशेष नोड दृष्टि नहीं।","In-sign degrees lower arcsecond tak. Rahu-Ketu node hain; disputed dignity nahin. Classical graha drishti, special node drishti nahin.")}</p>'+planet_rows(F,l)+house_table(F,l)
        nav='<nav aria-label="Contents"><div class="label">'+l.t("Contents","विषय-सूची","Contents")+'</div><ol>'+''.join(f'<li><a href="#{i}">{t}</a></li>' for i,t in names)+'</ol></nav>'
        body=hdr+summary+nav+section(1,*names[0],glance)+section(2,*names[1],notice+"".join(topics)+partner_section(F,inp,l))+section(3,*names[2],birth+technical)+section(4,*names[3],timing(F,l,rows))+section(5,*names[4],annual(F,l,rows,recorded))+section(6,*names[5],combinations(F,l))+section(7,*names[6],appendix(F,l,recorded))
    footer='<footer class="footer"><p>'+disclaimer+'</p><p>'+l.t("Sources and conventions: Swiss Ephemeris (Astrodienst); whole-sign and Parashari house/aspect conventions; Vimshottari calendar. Traditional schools differ. Calculated dates and main chart are checkable in the chart JSON when unlocked.",
        "स्रोत और पद्धति: स्विस एफेमेरिस (एस्ट्रोडिएंस्ट), पूर्ण राशि व पराशरी भाव-दृष्टि नियम, विंशोत्तरी कैलेंडर। परंपराओं में मतभेद हैं। अनलॉक पर चार्ट JSON में गणना की तिथियाँ व मुख्य कुंडली जाँची जा सकती हैं।",
        "Sources: Swiss Ephemeris (Astrodienst), whole-sign / Parashari rules, Vimshottari calendar. Parampara alag ho sakti hain. Unlock par chart JSON mein dates aur main chart check kar sakte hain.")+'</p><p class="sources"><a href="https://www.astro.com/swisseph/" target="_blank" rel="noopener noreferrer">Swiss Ephemeris</a> · <a href="https://wellcomecollection.org/works/afmgm695" target="_blank" rel="noopener noreferrer">Brihat Jataka (1885)</a> · <a href="https://vedicpupil.in/library/books/brihat-parashara-hora-shastra/chapter-6" target="_blank" rel="noopener noreferrer">BPHS · divisional charts</a> · <a href="https://www.wisdomlib.org/hinduism/book/phaladeepika-by-mantreswara-text-and-translation/d/doc1621587.html" target="_blank" rel="noopener noreferrer">Phaladeepika · house interpretation</a></p></footer>'
    html=f'<!doctype html><html lang="{"hi" if l.lang=="hi" else "en"}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Kundali · Life &amp; Timing</title><style>{face_css()}{CSS}</style></head><body data-edition="unified" data-lang="{l.lang}"><main>{body}{footer}</main></body></html>'
    return html,SimpleNamespace(facts=F,ics="" if preview else calendar_text(rows,F,snap))
