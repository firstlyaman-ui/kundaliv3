"""Reader-first guide for the paid Complete Kundali.

All personalized facts come from the already-computed chart and established
topic rules. The guide adds no planetary calculations or event predictions.
"""
from html import escape

from ..lex import dlong, pl, sign
from ..interp.gen import Gen
from ..interp.topics import CAREER_BY, CHILD, TOPIC
from ..manglik import label as manglik_label


GUIDE_CSS = """
#reader-guide{margin:8mm 0 10mm;padding:0;font-family:Mukta,'Noto Sans Devanagari',system-ui,sans-serif;
  color:var(--report-ink,#26333d);line-height:1.55;overflow-wrap:anywhere}
#reader-guide .rg-eyebrow{font-size:11pt;letter-spacing:.02em;font-weight:700;color:var(--report-accent,#284b70)}
#reader-guide h2{font-size:clamp(23px,5.8vw,31px)!important;color:var(--report-accent,#284b70);margin:1mm 0 2.5mm;line-height:1.25}
#reader-guide .rg-intro{background:var(--report-tint,#eaf0f8);border:1px solid var(--report-border,#b0c2d6);
  border-radius:10px;padding:3.8mm;margin:3mm 0}
#reader-guide p{margin:0 0 1.4mm;font-size:15px;line-height:1.5;text-align:left}
#reader-guide .rg-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:3mm;margin-top:3mm}
#reader-guide article{min-width:0;background:#fff;border:1px solid var(--report-border,#b0c2d6);
  border-radius:10px;padding:3.4mm;break-inside:avoid;page-break-inside:avoid;box-shadow:0 2px 7px #1e375408}
#reader-guide h3{font:700 17px/1.38 Mukta,'Noto Sans Devanagari',system-ui,sans-serif!important;
  color:var(--report-accent,#284b70);margin:0 0 2mm}
#reader-guide .rg-evidence{border-top:1px solid var(--report-border,#b0c2d6);padding-top:1.5mm;margin-top:1.6mm}
#reader-guide .rg-sub{display:block;font-weight:400;font-size:.96em;margin-top:1mm}
#reader-guide .rg-links{margin-top:1.8mm;font-size:14px;display:flex;gap:3mm;flex-wrap:wrap}
#reader-guide a{font-weight:700;color:var(--report-accent,#284b70);text-decoration:underline;text-underline-offset:2px}
#reader-guide a:focus-visible{outline:2px solid var(--report-accent,#284b70);outline-offset:2px}
#reader-guide .rg-note{margin-top:3mm;color:var(--report-ink,#26333d);border-top:1px solid var(--report-border,#b0c2d6);padding-top:2.5mm}
@media screen and (max-width:700px){#reader-guide .rg-grid{grid-template-columns:1fr}#reader-guide article{padding:3.4mm}}
@media print{
  #reader-guide{margin:1mm 0 4mm;break-before:page;page-break-before:always;break-after:page;page-break-after:always;color:#202020!important}
  #reader-guide .rg-grid{display:block}
  #reader-guide article{padding:2.3mm 3mm;border-color:#aaa;background:#fff!important;box-shadow:none;margin-bottom:2.3mm}
  #reader-guide .rg-intro{background:#fff!important;border-color:#aaa}
  #reader-guide h2{font-size:19pt!important;color:#222!important}
  #reader-guide h3{font-size:12pt!important;color:#222!important;margin-bottom:1mm}
  #reader-guide p,#reader-guide .rg-links{font-size:10.5pt;line-height:1.4}
  #reader-guide .rg-evidence,#reader-guide .rg-note{border-color:#aaa}
  #reader-guide a,#reader-guide .rg-eyebrow{color:#222!important}
}
"""


def render_reader_guide(R, lang):
    """Render a concise, evidence-linked orientation before the long report."""
    F = R.F
    c = F.c
    child = F.child
    src = CHILD if child else TOPIC
    gen = Gen(F, "en", "पाठक", "Reader", R.inp.get("gender", "M"))

    def pair(hi, en):
        if lang == "hi":
            return escape(str(hi))
        if lang == "en":
            return escape(str(en))
        return f'<span lang="hi">{escape(str(hi))}</span><span lang="en" class="rg-sub">{escape(str(en))}</span>'

    def labeled(label, details):
        hi = f'<strong>{escape(label[0])}:</strong> {escape(details[0])}'
        en = f'<strong>{escape(label[1])}:</strong> {escape(details[1])}'
        if lang == "hi":
            return hi
        if lang == "en":
            return en
        return f'<span lang="hi">{hi}</span><span lang="en" class="rg-sub">{en}</span>'

    def join_pairs(items):
        return ("; ".join(x[0] for x in items), "; ".join(x[1] for x in items))

    def ruler(h):
        p = F.lord(h)
        loc = F.h_of(p)
        return (f"भाव {h} का स्वामी {pl(p, 'hi')}, भाव {loc} में है",
                f"House {h} ruler {pl(p, 'en')} is in house {loc}")

    def chart_evidence(*houses):
        a, b = join_pairs([ruler(h) for h in houses])
        return (a + "।", b + ".")

    def topic_note(key):
        """Reuse the full report's topic level, including its marriage-specific rule."""
        topic = src[key]
        if key == "vivah":
            topic = dict(topic, k=("Venus",) if R.inp.get("gender", "M") == "M" else ("Jupiter",))
        level = gen.topic_level(topic)
        if key == "vivah" and level == "good" and sum(
                p in ("Saturn", "Mars", "Rahu", "Ketu", "Sun") for p in F.occ(7)) >= 2:
            level = "mixed"
        return {
            "good": ("इस विषय में पारंपरिक कुंडली संकेत अपेक्षाकृत सहायक हैं।",
                     "The traditional chart reading is relatively supportive in this area."),
            "mixed": ("इस विषय में मिले-जुले कुंडली संकेत हैं। योजना और नियमित प्रयास पर ध्यान दें।",
                      "This area has mixed traditional chart indications. Focus on planning and steady effort."),
            "care": ("इस विषय में पारंपरिक पद्धति अधिक ध्यान और धैर्य का संकेत देती है। यह किसी बाधा की भविष्यवाणी नहीं है।",
                     "The traditional reading suggests extra attention and patience here. This does not predict a setback."),
        }[level]

    def card(title, evidence, answer, action, links):
        link_html = "".join(f'<a href="#{key}">{pair(*label)}</a>' for key, label in links)
        return (f'<article><h3>{pair(*title)}</h3>'
                f'<p>{pair(*answer)}</p>'
                f'<p class="rg-evidence">{labeled(("कुंडली का आधार", "Chart basis"), evidence)}</p>'
                f'<p>{labeled(("आप क्या कर सकते हैं", "What you can do"), action)}</p>'
                f'<div class="rg-links">{link_html}</div></article>')

    def link(key, hi, en):
        return (key, (hi, en))

    md, ad = F.cur_md, F.cur_ad
    time_info = (
        f"{pl(md[0], 'hi')} महादशा ({dlong(F.T[md][1], 'hi')} तक); {pl(ad[1], 'hi')} अंतर्दशा ({dlong(F.T[ad][1], 'hi')} तक)।",
        f"{pl(md[0], 'en')} major period (until {dlong(F.T[md][1], 'en')}); "
        f"{pl(ad[1], 'en')} sub-period (until {dlong(F.T[ad][1], 'en')})."
    ) if md and ad and md in F.T and ad in F.T else (
        "वर्तमान दशा अवधि उपलब्ध नहीं है।", "A current planetary period is not available.")
    ss = F.saturn_status()
    if ss.get("kind") and ss["kind"][0] == "sade" and ss.get("cur"):
        phase = ss["kind"][1]
        end = ss["cur"][2]
        saturn = (f"अभी साढ़ेसाती का चरण {phase} है; इस चरण का अगला परिवर्तन {dlong(end, 'hi')} को है।",
                  f"Sade sati phase {phase} is active; this phase changes next on {dlong(end, 'en')}.")
    elif ss.get("kind") and ss["kind"][0] != "sade" and ss.get("cur"):
        end = ss["cur"][2]
        saturn = (f"अभी ढैया का चरण है; इस चरण का अंत {dlong(end, 'hi')} को है।",
                  f"A dhaiya phase is active; this phase ends on {dlong(end, 'en')}.")
    elif ss.get("next"):
        start = ss["next"][0]
        saturn = (f"अभी साढ़ेसाती सक्रिय नहीं है; अगली गणितीय अवधि {dlong(start, 'hi')} से शुरू होती है।",
                  f"Sade sati is not active now; the next calculated interval starts {dlong(start, 'en')}.")
    elif ss.get("cur"):
        saturn = ("अभी साढ़ेसाती सक्रिय नहीं है।", "Sade sati is not active now.")
    else:
        saturn = ("इस तिथि पर शनि की अवधि उपलब्ध नहीं है।", "Saturn's phase is not available for this date.")

    def career_note():
        level_hi, level_en = topic_note("karya")
        fields_hi, fields_en = CAREER_BY[F.lord(10)]
        # The longer report shows the same career-area associations; these
        # short examples invite exploration, rather than prescribe an outcome.
        fields_hi = " और ".join(fields_hi.split(", ")[:2])
        fields_en = " and ".join(fields_en.split(", ")[:2])
        return (f"{level_hi} परंपरा में भाव 10 के स्वामी को {fields_hi} जैसे विषयों से भी जोड़ा जाता है।",
                f"{level_en} Traditionally the career-house ruler is also associated with areas such as {fields_en}.")

    cards = [
        card(("अभी जीवन का कौन-सा दौर है?", "Which life period am I in?"),
             time_info,
             saturn,
             ("दशा की तिथियों को योजना की याद की तरह लें, घटनाओं की गारंटी नहीं।",
              "Use period dates as planning prompts, not deadlines for life events."),
             [link("dashaphal", "दशा का अर्थ", "Dasha meaning"), link("sadesati", "शनि के चरण", "Saturn phases"), link("timing", "10 वर्ष के संकेत", "10-year timeline")]),
    ]
    if not child:
        cards.extend([
            card(("नौकरी, व्यापार या करियर?", "Job, business or career?"), chart_evidence(10, 7),
                 career_note(),
                 ("अपनी रुचि, कौशल, नौकरी की सुरक्षा और व्यापार की लागत की तुलना करें। नई भूमिका या कारोबार को छोटे स्तर पर आज़माएँ।",
                  "Compare your interests, skills, job security and business costs. Test a new role or venture on a small scale."),
                 [link("karya", "करियर पढ़ें", "Career details"), link("sajhedari", "साझेदारी", "Business partnerships"), link("timing", "समय-संकेत", "Timing")]),
            card(("कमाई और बचत कैसे सँभालें?", "How can I manage income and savings?"), chart_evidence(2, 11),
                 topic_note("dhan"),
                 ("मासिक खर्च और बचत लिखें। कर्ज और निवेश का निर्णय वास्तविक आय व योग्य सलाह पर लें, कुंडली पर नहीं।",
                  "Track spending and savings each month. Base debt and investment choices on real finances and qualified advice, not a chart."),
                 [link("dhan", "धन विचार", "Money details"), link("share", "निवेश सावधानी", "Investment cautions")]),
            card(("विवाह और रिश्तों में क्या ध्यान रखें?", "What matters in marriage and relationships?"), chart_evidence(7),
                 topic_note("vivah"),
                 ("खुलकर अपेक्षाएँ, परिवार, काम और धन पर बात करें। विवाह की तारीख या साथी का चुनाव कुंडली से तय नहीं होता।",
                  "Discuss expectations, family, work and money openly. A chart cannot determine a wedding date or choose a partner."),
                 [link("vivah", "विवाह व रिश्ते", "Relationship details")] +
                 ([link("guna", "दिए गए साथी का मिलान", "Supplied partner comparison")] if R.partner else [])),
            card(("परिवार, संतान और पढ़ाई?", "Family, children and learning?"), chart_evidence(4, 5),
                 topic_note("shiksha"),
                 ("सीखने की अपनी रुचि का अभ्यास करें और परिवार को समय दें। संतान या स्वास्थ्य के बारे में कुंडली से निश्चित निष्कर्ष न लें।",
                  "Explore learning interests and make time for family. A chart does not establish fertility, childbirth or health outcomes."),
                 [link("shiksha", "शिक्षा", "Education"), link("parivar", "परिवार", "Family"), link("santan", "संतान", "Children")]),
            card(("घर, संपत्ति और यात्रा?", "Home, property and travel?"), chart_evidence(4, 12),
                 topic_note("bhumi"),
                 ("घर या यात्रा के निर्णय से पहले बजट, दस्तावेज़, सुरक्षा और काम की ज़रूरतें देखें।",
                  "Check affordability, documents, safety and work needs before property or travel decisions."),
                 [link("bhumi", "घर व संपत्ति", "Home and property"), link("yatra", "यात्रा", "Travel")]),
        ])
    else:
        cards.extend([
            card(("पढ़ाई में कैसे मदद करें?", "How can parents support learning?"), chart_evidence(4, 5),
                 topic_note("shiksha"),
                 ("रुचि के अनुसार छोटे पढ़ाई सत्र रखें। शिक्षक की प्रतिक्रिया और बच्चे की अपनी गति को प्राथमिकता दें।",
                  "Try short learning sessions that fit the child's interests. Prioritize teacher feedback and the child's own pace."),
                 [link("shiksha", "शिक्षा", "Learning"), link("smriti", "एकाग्रता", "Concentration"), link("vidyalaya", "विद्यालय", "School")]),
            card(("रुचि और प्रतिभा कैसे खोजें?", "How can I discover interests and talents?"), chart_evidence(3, 5),
                 topic_note("pratibha"),
                 ("कला, खेल, भाषा और विज्ञान जैसे विकल्प आज़माने दें। कोई प्रतिभा या भविष्य का करियर जन्म से तय नहीं होता।",
                  "Offer a variety of arts, sports, language and science activities. No talent or future career is fixed at birth."),
                 [link("pratibha", "रुचि और प्रतिभा", "Interests and talents"), link("karya", "दीर्घकालीन विषय", "Long-term themes")]),
            card(("परिवार और दोस्तों से कैसा जुड़ाव?", "How can family and friendships grow?"), chart_evidence(4, 11),
                 topic_note("parivar"),
                 ("बच्चे की बात सुनें, साथ में समय बिताएँ और दोस्त बनाने का सुरक्षित अवसर दें।",
                  "Listen, spend time together and provide safe opportunities to make friends."),
                 [link("parivar", "परिवार", "Family"), link("maitri", "मैत्री", "Friendships"), link("parents", "माता-पिता का मार्गदर्शन", "Guidance for parents")]),
        ])

    basis_moon = (f"चंद्रमा {sign(c.sign('Moon'), 'hi')} राशि में, भाव {c.house('Moon')} में है।",
                  f"The Moon is in {sign(c.sign('Moon'), 'en')}, house {c.house('Moon')}.")
    cards.append(card(("मन, दिनचर्या और सेहत का ध्यान", "Well-being, emotions and daily habits"), basis_moon,
                      ("परंपरा में चंद्रमा को भावनाओं और दिनचर्या की चर्चा में देखा जाता है। यह मन या शरीर की स्थिति की जाँच नहीं है।",
                       "Traditionally the Moon is read when discussing emotions and habits. This cannot assess mental or physical health."),
                      ("नींद, आराम और भरोसेमंद लोगों से बातचीत को अहमियत दें। किसी स्वास्थ्य चिंता पर योग्य चिकित्सक से बात करें।",
                       "Prioritize rest, sleep and trusted support. Consult a qualified health professional for any health concerns."),
                      [link("man", "भावनाएँ", "Emotions"), link("dincharya", "दिनचर्या", "Daily routine"), link("swasthya", "स्वास्थ्य की सीमा", "Health limitations")]))

    m = F.manglik()
    ny = len(F.yogas())
    if child:
        y_evidence = (f"इस रिपोर्ट के नियमों में {ny} योग दर्ज हैं।",
                      f"This report's rules identify {ny} yoga combinations.")
    else:
        y_evidence = (f"इस रिपोर्ट के नियमों में {ny} योग दर्ज हैं। मांगलिक नियम: {manglik_label(m, 'hi')}।",
                      f"This report's rules identify {ny} yoga combinations. Manglik rule: {manglik_label(m, 'en')}.")
    cards.append(card(("योग, दोष और उपाय का अर्थ", "What do yogas, doshas and remedies mean?"), y_evidence,
                      ("योग और दोष ग्रहों के विशेष मेल के पारंपरिक नाम हैं। इनके होने या न होने से किसी का मूल्य, भाग्य या जीवन तय नहीं होता।",
                       "Yogas and doshas are traditional names for particular planetary combinations. They do not determine anyone's worth, luck or future."),
                      ("सरल, स्वैच्छिक अभ्यास चुन सकते हैं; महँगे रत्न या अनुष्ठान आवश्यक नहीं हैं।",
                       "You may choose simple, voluntary practices; expensive gemstones or rituals are not necessary."),
                      [link("yoga", "योग का विवरण", "Yoga details"), link("dosha", "दोष की व्याख्या", "Dosha explanation"), link("upay", "वैकल्पिक उपाय", "Optional remedies")]))
    alert = ""
    if R.pj.get("mismatch"):
        alert = f'<p><strong>{pair("गणना में अंतर मिला है।", "A position comparison detected a discrepancy.")}</strong> {pair("सत्यापन तालिका में जाँच करें और तब तक फल पर निर्भर न रहें।", "Review the verification table before relying on any interpretation.")}</p>'
    return (
        f'<section id="reader-guide" aria-labelledby="reader-guide-title">'
        f'<div class="rg-eyebrow">{pair("संपूर्ण जन्म-पत्रिका · पाठक मार्गदर्शिका", "Complete Kundali · Reader guide")}</div>'
        f'<h2 id="reader-guide-title">{pair("यहाँ से शुरुआत करें", "Start here: the questions that matter")}</h2>'
        f'<div class="rg-intro"><p>{pair(f"रिपोर्ट का समय-संदर्भ: {dlong(F.now, 'hi')}।", f"Report reference date: {dlong(F.now, 'en')}.")}</p><p>{pair("चुनें कि आप किस प्रश्न का उत्तर समझना चाहते हैं। प्रत्येक विषय में सरल अर्थ, जन्म कुंडली का वास्तविक आधार और अगला व्यावहारिक कदम है।", "Choose a question you want to understand. Each topic gives a plain-language reading, its actual birth-chart basis and a practical next step.")}</p>'
        f'<p>{pair("भाव कुंडली में जीवन के 12 विषयों के स्थान हैं; स्वामी उस भाव की राशि से जुड़ा ग्रह है। ये पारंपरिक व्याख्याएँ हैं, वैज्ञानिक रूप से सिद्ध भविष्यवाणियाँ नहीं।", "Houses are the chart's twelve traditional life areas; a ruler is the planet assigned to a house's sign. These are traditional interpretations, not scientifically established forecasts.")}</p>'
        f'{alert}<div class="rg-links"><a href="#glance">{pair("जन्म कुंडली एक नज़र में", "Birth chart at a glance")}</a><a href="#satyapan">{pair("गणना की जाँच", "Position verification")}</a><a href="#toc">{pair("विस्तृत विषय-सूची", "Full contents")}</a></div></div>'
        f'<div class="rg-grid">{"".join(cards)}</div>'
        f'<p class="rg-note">{pair("महत्वपूर्ण: ग्रहों की स्थिति और दशा की तिथियाँ गणना हैं; उनका जीवन पर अर्थ एक पारंपरिक व्याख्या है। निर्णय अपने अनुभव, वास्तविक तथ्य और विशेषज्ञ सलाह से लें।", "Important: Planetary positions and dasha dates are calculations; their meaning for life is a traditional interpretation. Base decisions on your experience, real evidence and qualified advice.")}</p></section>'
    )
