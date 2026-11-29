"""V7 chapter "When times are hard".

A practical companion for a difficult stretch: when the current period changes (so the hard time has an end date),
a 7-day / 30-day plan for six common situations, a few calm tools, and a prompt to remember what the person got
through before.

Design rules (tested in tests/test_hard_times.py):
- It never predicts anything bad and never lists difficult dates, windows or "bad periods".
- It never mentions death, disease predictions, curses, doshas, gems or paid remedies.
- Dates shown are only the dates on which the current period CHANGES, written without a promise of relief.
- It says plainly that it is a companion, not treatment or medical, legal or financial advice.
"""
from __future__ import annotations
import re

ADULT_SITUATION_KEYS = frozenset({"money", "relationship"})
_ADULT_LINE = re.compile(r"\balcohol\b|late-night screens to switch", re.I)

# (key, title_hi, title_en, this_week[(hi, en)], this_month[(hi, en)], gently[(hi, en)], script(hi, en) | None)
SITUATIONS = [
    ("money", "धन या नौकरी की चिंता", "Money or job worries",
     [("जो देना है और जो पक्का आना है, सब तारीख के साथ लिख लें। सिर में घूमते आँकड़े से साफ़ पन्ना कम डराता है।",
       "Write down every amount you owe and every amount you can count on, with dates. A clear page is less frightening than a number in your head."),
      ("जो रुक सकता है उसे रोकें या घटाएँ। किराया या किस्त, भोजन, दवा और स्कूल का खर्च पहले रखें।",
       "Pause or cut what can wait. Keep rent or instalments, food, medicine and school costs first."),
      ("एक ऐसे व्यक्ति को बताएँ जो मदद या सलाह दे सके। इसे अकेले न ढोएँ।",
       "Tell one person who can help or advise. Do not carry it alone.")],
     [("यदि कोई भुगतान देर से होगा, तो देय तारीख से पहले ही कर्ज़दाता या मकान-मालिक से बात करें, और ऐसी तारीख दें जो आप निभा सकें।",
       "If a payment will be late, speak to the lender or landlord before the due date, and offer a date you can keep."),
      ("हर दिन थोड़े-से आवेदन या संदेश भेजें। रोज़ के थोड़े प्रयास एक दिन के बड़े जोश से बेहतर होते हैं।",
       "Send a few applications or messages every day. A steady few beat one heroic burst."),
      ("बड़े कदम के मिलने तक बुनियादी खर्च चलाने के लिए एक छोटी आय, चाहे अंशकालिक ही हो, खोजें।",
       "Look for one small income, even part-time, to cover the basics while the larger step comes together.")],
     [("घबराहट में बड़ा कर्ज़ या जोखिम भरी योजना लेना।", "Taking a large loan or a risky scheme out of panic."),
      ("इस दौर से अपना मूल्य आँकना।", "Measuring your worth by this stretch.")],
     ("मैं तंग स्थिति में हूँ और मेरे पास एक तारीख तक चुकाने की योजना है। क्या हम इस पर सहमत हो सकते हैं?",
      "I am in a tight spot, and I have a plan to pay by a date I can keep. Can we agree on that?")),

    ("relationship", "रिश्ते में टूटन या चोट", "A relationship that is ending or hurting",
     [("रोज़ की दिनचर्या — भोजन, नींद, थोड़ी सैर — बनाए रखें, भले बाकी सब अस्थिर लगे।",
       "Keep your daily routine — meals, sleep, a walk — even if everything else feels unsteady."),
      ("एक भरोसेमंद मित्र या परिजन को बताएँ कि क्या हुआ, बिना उनसे पक्ष लेने को कहे।",
       "Tell one trusted friend or family member what happened, without asking them to take sides."),
      ("बड़े फैसले (घर छोड़ना, कानूनी कदम, अल्टीमेटम) कुछ दिन टालें। यदि आप सुरक्षित नहीं हैं, तो सुरक्षित जगह जाएँ और 112 पर कॉल करें।",
       "Put big decisions (moving out, legal steps, ultimatums) off by a few days. If you are not safe, go somewhere safe and call 112.")],
     [("वह अनभेजा पत्र लिखें जिसमें सब कुछ कह दें, और उसे अपने पास रखें।",
       "Write the unsent letter with everything you want to say, and keep it to yourself."),
      ("व्यावहारिक पक्ष की एक योजना बनाएँ: पैसा, घर, बच्चे, कागज़ात।",
       "Make one plan for the practical side: money, home, children, papers."),
      ("ऐसे लोगों के साथ समय बिताएँ जो आपसे ठीक होने का दिखावा नहीं माँगते।",
       "Spend time with people who do not ask you to be fine.")],
     [("थकान में देर रात संदेश भेजना।", "Sending messages late at night when you are tired."),
      ("हर किसी को कहानी दोहराना। दो श्रोता चुनें।", "Retelling the story to everyone. Choose two listeners.")],
     ("मैं आज कोई फैसला लेने को तैयार नहीं हूँ। चलिए, एक तय दिन फिर बात करें।",
      "I am not ready to decide today. Let us talk again on a day we both choose.")),

    ("health", "स्वास्थ्य की चिंता (अपनी या परिवार की)", "A health worry (yours or a family member's)",
     [("अपॉइंटमेंट या जाँच तय करें। हिम्मत आने का इंतज़ार न करें।",
       "Book the appointment or the test. Do not wait to feel braver."),
      ("जाने से पहले अपने लक्षण और प्रश्न लिख लें, और किसी को साथ ले जाएँ।",
       "Write down your symptoms and questions before you go, and take someone with you."),
      ("नींद, पानी और सादा भोजन स्थिर रखें। प्रतीक्षा के दिनों में यही सँभालते हैं।",
       "Keep sleep, water and simple food steady. They carry you through the waiting.")],
     [("डॉक्टर जो उपचार बताएँ, उसे करें। यह पुस्तक केवल साथी है, उसका विकल्प नहीं।",
       "Follow the treatment your doctor gives. This book is a companion only, never a replacement."),
      ("यदि आप किसी की देखभाल कर रहे हैं, तो बोझ बाँटें: रोज़ एक तय विश्राम, और एक व्यक्ति जो बारी ले सके।",
       "If you are caring for someone, share the load: one fixed rest time a day and one person who can take a turn."),
      ("डॉक्टर से पूछें कि आगे क्या, किस क्रम में होने वाला है।",
       "Ask the doctor what to expect next, and in what order.")],
     [("देर रात लक्षण खोजते रहना।", "Searching symptoms late at night."),
      ("इस पुस्तक की किसी बात को चिकित्सकीय राय मानना, या डर के कारण जाँच टालना।",
       "Treating anything in this book as a medical opinion, or putting off a check-up out of fear.")],
     None),

    ("grief", "शोक या हानि", "Grief or loss",
     [("कुछ सादा खाएँ, पानी पिएँ और विश्राम करें, भले नींद पूरी न आए।",
       "Eat something simple, drink water and rest, even if you cannot sleep fully."),
      ("छोटे व्यावहारिक कामों में लोगों की मदद लेने दें: भोजन, फ़ोन, भाग-दौड़।",
       "Let people help with small practical things: food, phone calls, errands."),
      ("महसूस करने का कोई सही ढंग नहीं होता। रोना, सुन्न होना और गुस्सा, सब सामान्य हैं।",
       "There is no right way to feel. Crying, numbness and anger are all ordinary.")],
     [("एक छोटा रोज़ का अनुष्ठान रखें जो उस व्यक्ति या उस हानि का हो: एक दीया, एक सैर, किसी ऐसे को फ़ोन जो उन्हें प्यार करता था।",
       "Keep one small daily ritual for the person or the loss: a lamp, a walk, a call to someone who also loved them."),
      ("दिनचर्या में धीरे-धीरे लौटें, रोज़ एक काम।",
       "Return to routine slowly, one task a day."),
      ("लहरों की आशा रखें। कठिन दिन तारीखों और त्योहारों के आसपास लौट सकते हैं।",
       "Expect waves. Hard days can return around dates and festivals.")],
     [("पहले हफ्तों में संपत्ति, स्थान या रिश्तों के बड़े फैसले।", "Big decisions about property, moving or relationships in the first weeks."),
      ("\"मज़बूत बनो\" सुनकर खुद को बाँधना। आप कह सकते हैं कि अभी सलाह के लिए तैयार नहीं हैं।",
       "Forcing yourself to be strong because you were told to. You may say you are not ready for advice.")],
     ("मुझे सलाह नहीं चाहिए। बस एक घंटा साथ बैठ जाइए।", "I do not need advice. I would like company for an hour.")),

    ("setback", "असफलता, परीक्षा या झटका", "Failure, an exam or a setback",
     [("एक वाक्य में लिखें कि क्या गलत हुआ और क्या आपके हाथ में नहीं था।",
       "Write in one sentence what went wrong and what was outside your control."),
      ("योजना बनाने से पहले एक दिन विश्राम करें। पहले घंटे की योजनाएँ अक्सर बहुत कठोर होती हैं।",
       "Rest for a day before planning. Plans made in the first hour are usually too harsh."),
      ("किसी ऐसे व्यक्ति से पूछें जो ऐसे दौर से गुज़रा हो कि वह कैसे उठा।",
       "Ask someone who has been through something similar how they got up.")],
     [("अगला छोटा कदम और उसकी तारीख चुनें (दोबारा प्रयास, दूसरा रास्ता, एक कौशल)।",
       "Choose the next small step and its date (another attempt, another route, a skill)."),
      ("पढ़ाई या काम छोटे, तय खंडों में करें, बीच में विश्राम के साथ।",
       "Study or work in short, fixed blocks with breaks in between."),
      ("एक ऐसी चीज़ जिसमें आप अच्छे हैं, जीवित रखें: खेल, हुनर, सेवा।",
       "Keep one thing you do well alive: a sport, a craft, a service.")],
     [("अपनी तुलना उन लोगों से करना जो दूसरे रास्ते पर हैं।", "Comparing yourself with people on a different road."),
      ("खुद को असफल कहना। कहें: \"यह प्रयास नहीं चला।\"", "Calling yourself a failure. Say instead: \"this attempt did not work.\"")],
     None),

    ("low", "मन भारी, अटका हुआ या सब से थका", "Feeling low, stuck or tired of everything",
     [("तीन आधार रखें: रोज़ एक ही समय उठना, एक भोजन बैठकर, और दस मिनट बाहर।",
       "Keep three anchors: wake at the same time, one meal sitting down, and ten minutes outside."),
      ("जिस काम से बच रहे हैं, उसे केवल दस मिनट के लिए करें।",
       "Do one thing you have been avoiding, for ten minutes only."),
      ("एक व्यक्ति को एक वाक्य में बताएँ कि आप सच में कैसे हैं।",
       "Tell one person, in one sentence, how you really are.")],
     [("नींद की एक तय खिड़की रखें और अंतिम घंटे में स्क्रीन से दूर रहें।",
       "Fix a sleep window and keep screens away in the last hour."),
      ("अधिकतर दिनों में 20 मिनट चलें या शरीर हिलाएँ।",
       "Walk or move for 20 minutes on most days."),
      ("यदि भारीपन दो सप्ताह से अधिक रहे, या काम, खाने या नींद पर असर डाले, तो डॉक्टर या परामर्शदाता से बात करें। यह समझदारी है, कमज़ोरी नहीं।",
       "If the heaviness lasts more than two weeks, or affects work, eating or sleep, speak to a doctor or a counsellor. That is sensible, not weak.")],
     [("बेहतर महसूस होने का इंतज़ार करके ही कुछ करना। अक्सर कदम पहले आता है, मन बाद में।",
       "Waiting to feel better before you act. The step often comes first and the mood after."),
      ("मन को बंद करने के लिए शराब या देर रात की स्क्रीन।", "Using alcohol or late-night screens to switch the mind off.")],
     None),
]

CALM = [
    ("साँस: 4 गिनती तक भीतर, 6 तक बाहर, पाँच मिनट। लंबी बाहर की साँस शरीर को शांत करती है।",
     "Breath: in for 4, out for 6, for five minutes. A longer out-breath settles the body."),
    ("ठहराव: पाँच चीज़ें जो दिखती हैं, चार जिन्हें छू सकते हैं, तीन जो सुनाई देती हैं।",
     "Grounding: name five things you can see, four you can touch, three you can hear."),
    ("रात की तीन पंक्तियाँ: आज क्या कठिन था, क्या काम आया, और कल के लिए एक बात।",
     "Three lines at night: what was hard today, what helped, and one thing for tomorrow."),
    ("एक छोटी भलाई किसी और के लिए। इससे मन हल्का होता है।",
     "One small kindness for someone else. It lifts the mind."),
]

BEFORE = [
    ("कोई कठिन समय याद करें जिससे आप पहले निकले हैं। पहले सप्ताह में आपने क्या किया?",
     "Think of a hard time you have already come through. What did you do in the first week?"),
    ("उस समय कौन-सा व्यक्ति या कौन-सी आदत आपके साथ खड़ी रही?",
     "Which person or habit stood with you then?"),
    ("आज उसमें से कौन-सी एक बात दोहराई जा सकती है?",
     "Which one of those things could you repeat today?"),
]


def _list(P, rows):
    return "<ul>" + "".join(f"<li>{P(h, e)}</li>" for h, e in rows) + "</ul>"


def _change_dates(lg, D, tech, now):
    """Only the dates on which the current period CHANGES. No difficult windows are listed."""
    T, P = lg.t, lg.p
    lines = []
    try:
        cur = D.at(now)
        md, ad = cur[0], cur[1]
        ad_end = next((b for a, b, k in sorted(D.lv[2]) if a <= now < b), None)
        md_end = next((b for a, b, k in sorted(D.lv[1]) if a <= now < b), None)
        if ad_end:
            nxt = next((k for a, b, k in sorted(D.lv[2]) if abs((a - ad_end).total_seconds()) < 86400 * 2), None)
            nxt_l = nxt[1] if nxt and len(nxt) > 1 else None
            hi = f"आप अभी {lg.pl(md)} के बड़े अध्याय में {lg.pl(ad)} का उप-अध्याय जी रहे हैं। यह {lg.ym(ad_end)} में बदलता है" + (f" और {lg.pl(nxt_l)} का उप-अध्याय शुरू होता है।" if nxt_l else "।")
            en = f"You are now in the {lg.pl(ad)} sub-period of the longer {lg.pl(md)} period. It changes in {lg.ym(ad_end)}" + (f", when the {lg.pl(nxt_l)} sub-period begins." if nxt_l else ".")
            lines.append(P(hi, en))
        if md_end:
            lines.append(P(f"{lg.pl(md)} का बड़ा अध्याय {lg.ym(md_end)} तक चलता है।",
                           f"The longer {lg.pl(md)} period runs until {lg.ym(md_end)}."))
    except Exception:
        pass
    try:
        tr = (tech or {}).get("transits") or {}
        for key, hi, en in (("sade", "शनि का धीमा चरण (चंद्रमा के निकट)", "Saturn's slow stretch near your Moon"),
                            ("ashtama", "शनि का आठवें स्थान का चरण", "Saturn's eighth-house stretch"),
                            ("kantaka", "शनि का कंटक चरण", "Saturn's demanding transit stretch")):
            row = next((r for r in tr.get(key, []) if r.get("current")), None)
            if row:
                lines.append(P(f"{hi} {lg.ym(row['end'])} तक चलता है। लोग इसे अक्सर घटनाओं की तरह नहीं, भारीपन की तरह महसूस करते हैं।",
                               f"{en} lasts until {lg.ym(row['end'])}. People often feel it as heaviness more than as events."))
                break
    except Exception:
        pass
    if not lines:
        return ""
    return (f'<h3 class="s">{T("यह दौर कब बदलता है", "When this period changes")}</h3>'
            + "<ul>" + "".join(f"<li>{x}</li>" for x in lines) + "</ul>"
            + f'<p>{P("इस पद्धति में दौर बदलते हैं, और तारीख आने पर दिनों का रंग भी बदलता है। पर तारीख अपने-आप राहत का वादा नहीं है — आप अभी जो करते हैं, वही बड़ा हिस्सा है।", "In this system periods change, and the colour of the days changes with them. But a date is not a promise of relief on its own — what you do now is the larger part.")}</p>')


def situations_for_age(age):
    """Under 16: drop adult-only situations and lines (money/job, ending relationships, alcohol)."""
    if age is None or age >= 16:
        return list(SITUATIONS)
    out = []
    for key, thi, ten, wk, mo, gentle, script in SITUATIONS:
        if key in ADULT_SITUATION_KEYS:
            continue
        def _ok(rows):
            return [row for row in rows if not _ADULT_LINE.search(row[1])]
        out.append((key, thi, ten, _ok(wk), _ok(mo), _ok(gentle), script))
    return out


def render_hard_times(lg, D, tech, now, birth) -> str:
    T, P = lg.t, lg.p
    age = max(0.0, (now - birth).days / 365.25) if birth else 99.0
    out = ['<div class="prose ht">']
    out.append(f'<p>{P("यह अध्याय एक कठिन दौर के लिए है। इसका उद्देश्य अगले कुछ दिनों और सप्ताहों को पार करने में मदद करना है। यह कुछ बुरा होने की भविष्यवाणी नहीं करता, और कठिन तारीखों की सूची नहीं देता। जो हिस्सा आपके काम का हो, ले लें; बाकी छोड़ दें।", "This chapter is for a hard stretch. It is written to help you get through the next days and weeks. It does not predict anything bad and it does not list difficult dates. Take the part that fits, and leave the rest.")}</p>')
    if age < 16:
        out.append(f'<p class="note">{P(f"चूँकि वर्तमान आयु लगभग {int(age)} वर्ष है, धन-नौकरी, टूटते रिश्ते और शराब जैसी वयस्क स्थितियाँ यहाँ नहीं दिखाई गई हैं। यह अध्याय मुख्य रूप से माता-पिता या देखभाल करने वाले के लिए है, और जहाँ फिट बैठे, युवा पाठक के लिए भी।", f"Because the current age is about {int(age)}, adult situations such as money or job worries, a relationship that is ending, and alcohol are omitted here. This chapter is written mainly for a parent or carer, and for the young person where it fits.")}</p>')
    out.append(_change_dates(lg, D, tech, now))
    out.append(f'<h3 class="s">{T("अभी आपकी स्थिति कौन-सी है?", "Which of these is closest to your situation?")}</h3>')
    for key, thi, ten, wk, mo, gentle, script in situations_for_age(age):
        body = (f'<h4>{T("इस सप्ताह", "This week")}</h4>{_list(P, wk)}'
                f'<h4>{T("इस महीने", "This month")}</h4>{_list(P, mo)}'
                f'<h4>{T("इनसे नरम रहें", "Go gently with")}</h4>{_list(P, gentle)}')
        if script:
            body += f'<h4>{T("कहने के लिए शब्द", "Words you can use")}</h4><p>{P(*script)}</p>'
        out.append(f'<details class="ht-d" id="ht-{key}"><summary>{T(thi, ten)}</summary>{body}</details>')
    out.append(f'<h3 class="s">{T("शांत रखने वाले छोटे साधन", "Small tools that calm")}</h3>{_list(P, CALM)}')
    out.append(f'<h3 class="s">{T("जो आप पहले पार कर चुके हैं", "What you have already come through")}</h3>{_list(P, BEFORE)}')
    out.append(f'<p class="warn">{P("यह अध्याय एक साथी है, उपचार नहीं, और चिकित्सा, कानूनी या आर्थिक सलाह भी नहीं है। यदि कठिन दौर आपकी नींद, खाने, काम या सुरक्षा पर कुछ सप्ताह से अधिक असर डाले, तो कृपया किसी भरोसेमंद व्यक्ति और डॉक्टर या परामर्शदाता से बात करें।", "This chapter is a companion, not treatment, and not medical, legal or financial advice. If a hard stretch affects your sleep, eating, work or safety for more than a few weeks, please talk to someone you trust and to a doctor or a counsellor.")}</p>')
    out.append("</div>")
    return "".join(out)
