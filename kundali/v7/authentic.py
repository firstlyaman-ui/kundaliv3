"""Authentic, plain-language personal insights for V7 Life Book.

Uses chart factors the engine already computes (Moon birth star, close
planetary pairings, Navamsa maturity arc, 2nd/4th/5th/7th/9th/10th/11th
houses, Dashamsa career leanings, and past Mahadasha turning points) without
exposing Sanskrit jargon or astrological tables.
"""

import re
from ..translit import d2l

# 27 Moon birth-star temperaments (0=Ashwini .. 26=Revati) in plain words
NAK_EN = [
    "quick-moving, independent, and eager to start fresh rather than wait around",
    "deeply feeling, creative, and protective of comfort and personal values",
    "sharp-minded, direct, proud, and determined once a goal is chosen",
    "warm, aesthetic, steady, and drawn to beauty, growth, and home comforts",
    "curious, observant, restless for variety, and quick to question surface answers",
    "intense, analytical, and forged by learning how to turn storms into clarity",
    "adaptable, resilient, and able to bounce back and rebuild after setbacks",
    "dutiful, protective, thoughtful, and anchored by steady habits and loyalty",
    "perceptive, private, strategic, and quick to read unspoken motives",
    "dignified, tradition-aware, proud of family roots, and drawn to respect",
    "affectionate, creative, sociable, and energized by warmth and appreciation",
    "fair-minded, reliable, structured, and happiest when promises are kept",
    "skillful, detail-oriented, clever with hands or systems, and practical",
    "imaginative, perfectionist, visually sharp, and eager to build something distinct",
    "freedom-loving, diplomatic, self-reliant, and adaptable across different circles",
    "driven, ambitious, focused, and unwilling to stop halfway on a big goal",
    "loyal, patient, organized, and able to build quiet strength through friendship",
    "protective, watchful, sharp-tongued under stress, and fiercely self-reliant",
    "investigative, candid, unafraid of root causes, and drawn to deep truth",
    "persuasive, confident, proud, and determined to win on personal terms",
    "principled, patient, enduring, and respected for quiet long-term consistency",
    "attentive, listening-first, studious, and able to absorb wisdom from mentors",
    "energetic, rhythmic, ambitious, and happiest when busy with tangible goals",
    "independent, private, analytical, and drawn to unconventional problem-solving",
    "idealistic, intense, reflective, and motivated by a deeper sense of purpose",
    "calm, wise, patient, and steady under pressure when others panic",
    "empathetic, imaginative, gentle, and protective of the people they care for",
]

NAK_HI = [
    "तेज़ चलने वाला, स्वतंत्र और इंतज़ार करने के बजाय नई शुरुआत करने को उत्सुक",
    "गहराई से महसूस करने वाला, रचनात्मक और अपने मूल्यों व सुख की रक्षा करने वाला",
    "तेज़ दिमाग, सीधा, स्वाभिमानी और लक्ष्य तय होने पर अडिग रहने वाला",
    "स्नेही, कलाप्रिय, स्थिर और घर के सुख व सुंदरता से जुड़ा रहने वाला",
    "जिज्ञासु, बारीकी से देखने वाला और ऊपरी जवाबों से संतुष्ट न होकर गहराई खोजने वाला",
    "तीव्र, विश्लेषणात्मक और कठिन अनुभवों से स्पष्टता निकालकर आगे बढ़ने वाला",
    "लचीला, सहनशील और झटकों के बाद फिर से संभलकर खड़ा होने वाला",
    "कर्तव्यनिष्ठ, सुरक्षात्मक, विचारशील और स्थिर आदतों व वफादारी से जुड़ा",
    "पैनी समझ वाला, निजी, रणनीतिक और अनकही बातों को जल्दी भाँप लेने वाला",
    "गरिमापूर्ण, परिवार की जड़ों से जुड़ा और सम्मान को गहराई से महत्व देने वाला",
    "स्नेही, रचनात्मक, मिलनसार और सराहना व गर्मजोशी से खिल उठने वाला",
    "न्यायप्रिय, भरोसेमंद, व्यवस्थित और वादे निभाने में विश्वास रखने वाला",
    "कुशल, बारीकी पर ध्यान देने वाला और व्यावहारिक काम में दक्ष",
    "कल्पनाशील, सटीक, दृश्य समझ वाला और कुछ अलग गढ़ने की चाह रखने वाला",
    "स्वतंत्रता-प्रिय, संतुलित, आत्मनिर्भर और नए माहौल में ढल जाने वाला",
    "महत्वाकांक्षी, केंद्रित और बड़े लक्ष्य को अधूरा न छोड़ने वाला",
    "वफादार, धैर्यवान, संगठित और मित्रता व अनुशासन से शक्ति बनाने वाला",
    "सुरक्षात्मक, सतर्क, तनाव में सीधा बोलने वाला और आत्मनिर्भर",
    "खोजी प्रवृत्ति का, स्पष्टवादी और सतह के नीचे असली सच जानने वाला",
    "प्रभावशाली, आत्मविश्वासी और अपनी शर्तों पर आगे बढ़ने का हौसला रखने वाला",
    "सिद्धांतवादी, धैर्यवान और लंबे समय की निरंतरता से सम्मान पाने वाला",
    "ध्यान से सुनने वाला, अध्ययनशील और अनुभवियों से सीखने वाला",
    "ऊर्जावान, महत्वाकांक्षी और ठोस लक्ष्यों पर काम करते हुए खुश रहने वाला",
    "स्वतंत्र, निजी, विश्लेषणात्मक और अलग ढंग से समस्या सुलझाने वाला",
    "आदर्शवादी, चिंतनशील और गहरे उद्देश्य से प्रेरित रहने वाला",
    "शांत, समझदार, धैर्यवान और दबाव में भी संतुलन बनाए रखने वाला",
    "सहानुभूतिपूर्ण, कल्पनाशील, सौम्य और अपनों की रक्षा करने वाला",
]

# 12 sign archetypes for D9 maturity arc ("How you evolve with age")
EVOLVE_EN = [
    "more decisive, bold, and willing to take direct initiative",
    "calmer, more financially grounded, and focused on durable comfort",
    "more communicative, adaptable, and curious about ideas and networks",
    "warmer, more family-anchored, and protective of inner peace",
    "more self-assured, dignified, and comfortable stepping into leadership",
    "more methodical, discerning, and skilled at practical problem-solving",
    "more diplomatic, relationship-aware, and focused on fair balance",
    "deeper, more private, resilient, and focused on substance over show",
    "more philosophical, optimistic, and drawn to mentoring or bigger horizons",
    "more disciplined, patient, and focused on lasting career stature",
    "more independent, original, and guided by wider social or systemic goals",
    "gentler, more intuitive, forgiving, and at ease with quiet inner life",
]

EVOLVE_HI = [
    "अधिक निर्णायक, साहसी और सीधी पहल करने वाला",
    "अधिक शांत, आर्थिक रूप से स्थिर और टिकाऊ सुख पर केंद्रित",
    "अधिक संवादकुशल, लचीला और नए विचारों व संपर्कों के प्रति उत्सुक",
    "अधिक स्नेही, परिवार से जुड़ा और भीतरी शांति की रक्षा करने वाला",
    "अधिक आत्मविश्वासी, गरिमापूर्ण और नेतृत्व संभालने में सहज",
    "अधिक व्यवस्थित, परखने वाला और व्यावहारिक हल निकालने में कुशल",
    "अधिक संतुलित, रिश्तों के प्रति सजग और न्यायप्रिय",
    "अधिक गहरा, शांत, सहनशील और दिखावे से ज़्यादा सार को महत्व देने वाला",
    "अधिक दार्शनिक, आशावादी और बड़े दृष्टिकोण व मार्गदर्शन की ओर झुका",
    "अधिक अनुशासित, धैर्यवान और स्थायी प्रतिष्ठा बनाने पर केंद्रित",
    "अधिक स्वतंत्र, मौलिक और व्यापक सामाजिक या व्यवस्थित लक्ष्यों से प्रेरित",
    "अधिक सौम्य, सहज ज्ञानी, क्षमाशील और भीतरी शांति में सहज",
]

# 12 learning & problem-solving styles (by 5th house sign)
LEARN_EN = [
    "fast hands-on trials, competitive challenges, and learning by doing",
    "steady step-by-step practice, visual examples, and building solid fundamentals",
    "conversation, questions, stories, reading, and connecting different ideas",
    "emotional context, real-life stories, and a calm, supportive study space",
    "big-picture goals, creative projects, and taking ownership of a topic",
    "structured notes, checklists, logic puzzles, and careful step-by-step analysis",
    "discussion, visual balance, collaborative study, and comparing two sides",
    "deep research, mystery-solving, and understanding how things work underneath",
    "broad concepts, philosophy, mentorship, and seeing why a subject matters",
    "disciplined schedules, mock tests, and methodical long-term revision",
    "independent exploration, technology, unconventional angles, and systems thinking",
    "imagination, storytelling, music or visuals, and quiet unhurried reflection",
]

LEARN_HI = [
    "सीधे प्रयोग, प्रतियोगी चुनौतियों और खुद करके सीखने",
    "नियमित अभ्यास, दृश्य उदाहरणों और बुनियाद पक्की करने",
    "बातचीत, सवाल-जवाब, कहानियों और विचारों को जोड़ने",
    "शांत माहौल, वास्तविक कहानियों और भावनात्मक जुड़ाव",
    "बड़े लक्ष्य, रचनात्मक प्रोजेक्ट और विषय की जिम्मेदारी लेने",
    "व्यवस्थित नोट्स, तर्क पहेलियों और बारीक चरण-दर-चरण विश्लेषण",
    "चर्चा, तुलनात्मक समझ और संतुलित सहयोगी अध्ययन",
    "गहरी खोजबीन, पहेलियाँ सुलझाने और भीतर की कार्यप्रणाली समझने",
    "बड़े सिद्धांतों, गुरुजनों के मार्गदर्शन और विषय का उद्देश्य समझने",
    "अनुशासित समय-सारिणी, नियमित अभ्यास और क्रमबद्ध दोहराव",
    "स्वतंत्र खोज, तकनीक और अलग दृष्टिकोण से समस्या सुलझाने",
    "कल्पना, कहानियों, चित्रों और शांत चिंतन",
]

# 12 career domain clusters (by 10th house / D10 sign)
CAREER_DOMAINS_EN = [
    "engineering, operations, sports, entrepreneurship, defense, or active leadership",
    "finance, banking, architecture, design, hospitality, luxury retail, or agriculture",
    "technology, analytics, media, writing, trade, law, or client advisory",
    "healthcare, counseling, hospitality, education, public service, or family business",
    "management, executive leadership, administration, law, politics, or creative direction",
    "accounting, data science, medicine, auditing, operations, consulting, or quality systems",
    "law, diplomacy, design, partnerships, marketing, luxury brands, or consulting",
    "research, medicine/surgery, investigation, finance/risk, cybersecurity, or strategy",
    "higher education, law, consulting, international trade, policy, or publishing",
    "corporate management, engineering, real estate, administration, finance, or manufacturing",
    "software, innovation, data systems, research, social enterprises, or independent consulting",
    "healthcare/healing, design, research, teaching, counseling, or global remote work",
]

CAREER_DOMAINS_HI = [
    "इंजीनियरिंग, संचालन, खेल, उद्यमिता या सक्रिय नेतृत्व",
    "वित्त, बैंकिंग, आर्किटेक्चर, डिज़ाइन, हॉस्पिटैलिटी या व्यवसाय",
    "तकनीक, डेटा विश्लेषण, मीडिया, लेखन, व्यापार, कानून या परामर्श",
    "स्वास्थ्य सेवा, शिक्षण, परामर्श, हॉस्पिटैलिटी या पारिवारिक व्यवसाय",
    "प्रबंधन, वरिष्ठ नेतृत्व, प्रशासन, कानून या रचनात्मक निर्देशन",
    "लेखा, डेटा साइंस, चिकित्सा, ऑडिट, संचालन या कंसल्टिंग",
    "कानून, डिज़ाइन, मार्केटिंग, व्यावसायिक साझेदारी या परामर्श",
    "शोध, चिकित्सा, जोखिम-विश्लेषण, साइबर सुरक्षा या रणनीति",
    "उच्च शिक्षा, कानून, परामर्श, अंतरराष्ट्रीय व्यापार या नीति",
    "कॉर्पोरेट प्रबंधन, इंजीनियरिंग, रियल एस्टेट, प्रशासन या वित्त",
    "सॉफ्टवेयर, नवाचार, डेटा सिस्टम, शोध या स्वतंत्र कंसल्टिंग",
    "स्वास्थ्य सेवा, डिज़ाइन, शोध, शिक्षण, परामर्श या वैश्विक काम",
]


def _orb(a, b):
    d = abs((a % 360.0) - (b % 360.0))
    return min(d, 360.0 - d)


def _close_pairings(cc):
    """Detect tight planetary pairings (<= 10 deg) and translate into plain traits."""
    pos = getattr(cc, "pos", {}) or {}
    pairs = [
        ("Saturn", "Ketu",
         "You carry a quietly serious, selective streak—preferring depth and real reliability over surface charm, and stepping back quickly when people feel insincere.",
         "आपमें एक शांत, गंभीर और चुनिंदा स्वभाव है — ऊपरी चमक-दमक से ज़्यादा आप सच्चे भरोसे और गहराई को महत्व देते हैं।"),
        ("Sun", "Rahu",
         "You have strong ambition and an independent voice; learning to manage pride and impatience around authority figures pays lifelong dividends.",
         "आपमें बड़ी महत्वाकांक्षा और स्वतंत्र सोच है; अधिकार वाले लोगों के साथ स्वाभिमान व धैर्य का संतुलन जीवन भर लाभ देता है।"),
        ("Moon", "Mars",
         "Your feelings and drive run hot and fast—giving strong earning energy and courage, while asking you to pause before speaking bluntly when frustrated.",
         "आपकी भावनाएँ और ऊर्जा बहुत तेज़ चलती हैं — यह साहस और कमाने की लगन देती है, बस गुस्से में सीधे शब्द बोलने से पहले रुकना ज़रूरी है।"),
        ("Sun", "Mercury",
         "Your mind and willpower work closely together, giving sharp analytical recall and persuasive speech when you avoid over-criticizing.",
         "आपकी बुद्धि और इच्छाशक्ति साथ मिलकर काम करती हैं, जिससे तेज़ विश्लेषण और प्रभावशाली बातचीत की क्षमता मिलती है।"),
        ("Moon", "Jupiter",
         "You have a warm, protective instinct and natural capacity to advise, comfort, or guide others during tough stretches.",
         "आपमें स्नेही और मार्गदर्शक स्वभाव है, जिससे कठिन समय में दूसरों को संभालने की क्षमता आती है।"),
        ("Venus", "Saturn",
         "In relationships and comfort, you value loyalty, maturity, and staying power far more than short-lived excitement.",
         "रिश्तों और सुख-सुविधा में आप क्षणिक उत्साह से अधिक वफादारी, परिपक्वता और स्थायित्व को महत्व देते हैं।"),
        ("Saturn", "Rahu",
         "You are willing to push past conventional limits through sheer persistence, though pacing your nervous energy prevents burnout.",
         "आप निरंतर प्रयास से पारंपरिक सीमाओं को पार करने की क्षमता रखते हैं, बस थकान से बचने के लिए गति संतुलित रखें।"),
        ("Jupiter", "Rahu",
         "You question inherited rules instead of accepting them blindly—which fuels originality when paired with grounded mentors.",
         "आप पुरानी बातों को आँख मूँदकर मानने के बजाय तर्क से परखते हैं — सही मार्गदर्शन मिलने पर यह मौलिक सोच बहुत आगे ले जाती है।"),
    ]
    out = []
    for p1, p2, en, hi in pairs:
        if p1 in pos and p2 in pos and _orb(pos[p1], pos[p2]) <= 10.5:
            out.append((en, hi))
    return out[:2]


def who_you_are_extras(cc, cur_age, P, T):
    """Section 2 enrichment: Moon birth-star temperament, close pairings, D9 evolution."""
    parts = []
    pos = getattr(cc, "pos", {}) or {}
    if "Moon" in pos:
        nak_idx = int((pos["Moon"] % 360.0) // (360.0 / 27.0)) % 27
        parts.append(
            f'<p>{P(f"आपके भीतर का स्वाभाविक भाव-जगत {NAK_HI[nak_idx]} है।", f"At an emotional level, you tend to be {NAK_EN[nak_idx]}.")}</p>'
        )
    for en, hi in _close_pairings(cc):
        parts.append(f'<p>{P(hi, en)}</p>')

    # First half vs. second half of life (D1 vs. D9 Navamsa maturity arc)
    if hasattr(cc, "varga"):
        d9_lagna = cc.varga("Asc", 9) % 12
        parts.append(
            f'<h3 class="s">{T("उम्र के साथ आप कैसे निखरते हैं", "How you evolve with age")}</h3>'
            f'<p>{P(f"जीवन के पहले भाग में आपका बाहरी स्वभाव परिस्थितियों से सीखता है, जबकि तीस के दशक के मध्य से आगे आप भीतर से {EVOLVE_HI[d9_lagna]} होते जाते हैं।", f"In the earlier decades of life you learn through outer experience, while from your early-to-mid thirties onward your inner center grows {EVOLVE_EN[d9_lagna]}.")}</p>'
        )
    return "".join(parts)


def behavior_and_playbook(cc, cur_age, P, T):
    """Everyday behavior patterns (speech, mother, father, peers) + age-matched playbook table."""
    h2 = [p for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu") if cc.house(p) == 2]
    h4 = [p for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu") if cc.house(p) == 4]
    h7 = [p for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu") if cc.house(p) == 7]
    h9 = [p for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu") if cc.house(p) == 9]

    if any(p in h2 for p in ("Mars", "Saturn", "Ketu", "Sun", "Rahu")):
        sp_en = "Under stress or fatigue, your words can turn sharper, drier, or more blunt than you actually intend. Pausing for five seconds before replying protects your closest relationships."
        sp_hi = "थकान या तनाव में आपके शब्द आपके असली इरादे से ज़्यादा सीधे, रूखे या तीखे हो सकते हैं। जवाब देने से पहले पाँच सेकंड रुकना रिश्तों को बहुत सहज रखता है।"
    else:
        sp_en = "Your natural speaking tone is composed and persuasive, though you can go quiet when you feel unheard rather than arguing loudly."
        sp_hi = "आपका स्वाभाविक लहज़ा संतुलित और प्रभावशाली है, हालांकि अनसुना महसूस होने पर आप बहस करने के बजाय चुप हो सकते हैं।"

    if any(p in h4 for p in ("Rahu", "Saturn", "Ketu", "Mars")):
        mo_en = "You care deeply about family duty and domestic security, yet you may feel periodic restlessness at home when routines feel chaotic or overly controlled."
        mo_hi = "आप घर और माँ के प्रति गहरी जिम्मेदारी महसूस करते हैं, पर अव्यवस्था या अत्यधिक दखल होने पर घर में कभी-कभी हल्की बेचैनी आ सकती है।"
    else:
        mo_en = "Home and maternal warmth anchor your mood strongly—you recover fastest in a peaceful, predictable household."
        mo_hi = "घर और माँ का शांत स्नेह आपके मन को सबसे जल्दी संभालता है — शांत व व्यवस्थित घर आपकी बड़ी ताकत है।"

    if any(p in h9 for p in ("Mars", "Rahu", "Saturn", "Ketu")):
        fa_en = "You respect real competence and honesty in your father and mentors, yet hold a strong independent mind; respectful discussion works far better than rigid orders."
        fa_hi = "आप पिता और गुरुजनों की ईमानदारी व योग्यता का सम्मान करते हैं, पर अपनी स्वतंत्र राय रखते हैं; कठोर आदेश से ज़्यादा सम्मानजनक संवाद काम करता है।"
    else:
        fa_en = "Guidance from your father, elders, or trusted mentors tends to steady your worldview and long-term choices."
        fa_hi = "पिता, बड़ों और भरोसेमंद मार्गदर्शकों की सलाह आपके जीवन के बड़े फैसलों को स्थिर दिशा देती है।"

    if any(p in h7 for p in ("Saturn", "Ketu", "Rahu", "Mars")):
        fr_en = "You are selective beneath a polite exterior—preferring a small circle of loyal, reliable friends over a loud crowd, and distancing yourself quickly if fairness is broken."
        fr_hi = "बाहरी विनम्रता के भीतर आप मित्रता में चुनिंदा हैं — भीड़ के बजाय कुछ सच्चे व भरोसेमंद साथी पसंद करते हैं और बेईमानी दिखने पर दूरी बना लेते हैं।"
    else:
        fr_en = "You warm up well in fair, reciprocal friendships and thrive around people who match your honesty and reliability."
        fr_hi = "आप ईमानदार और पारस्परिक मित्रता में बहुत सहज रहते हैं तथा भरोसेमंद लोगों के साथ अच्छा तालमेल बैठाते हैं।"

    if cur_age < 16:
        tb_title = T("क्या तरीका सबसे अच्छा काम करता है (परवरिश और पढ़ाई)", "What works best vs. what backfires (parenting & study)")
        rows = [
            (P("अकेले में शांत सम्मान के साथ गलती समझाना और कारण बताना।", "Correcting mistakes privately in a calm voice and explaining the 'why'."),
             P("सबके सामने डाँटना, चिढ़ाना या दूसरे बच्चों से तुलना करना।", "Public scolding, teasing, or comparing negatively with peers or cousins.")),
            (P("सीमा के भीतर छोटे विकल्प और वास्तविक जिम्मेदारी देना।", "Offering bounded choices and trusting them with small real responsibilities."),
             P("बिना संवाद के अचानक कठोर आदेश थोपना।", "Issuing abrupt, rigid commands with zero explanation.")),
            (P("प्रयास, धैर्य और साफ जाँच की सच्ची सराहना करना।", "Praising specific effort, patience, and careful checking."),
             P("जल्दबाज़ी में 'लापरवाह' या 'ज़िद्दी' जैसे ठप्पे लगाना।", "Using harsh permanent labels like 'careless' or 'stubborn'.")),
        ]
    else:
        tb_title = T("क्या आपको आगे बढ़ाता है बनाम क्या ऊर्जा खींचता है", "What helps you thrive vs. what drains you")
        rows = [
            (P("स्पष्ट लक्ष्य, लिखित योजना और तय दिनचर्या में काम करना।", "Clear goals, written plans, and a steady daily routine."),
             P("तनाव को अकेले मन में दबाए रखना और रात तक ओवरथिंकिंग करना।", "Bottling up stress privately and replaying worries late at night.")),
            (P("सीधी, तथ्य-आधारित और सम्मानजनक बातचीत।", "Direct, honest, fact-based conversation built on mutual respect."),
             P("अस्पष्ट वादे, दफ्तर की राजनीति या लापरवाह साझेदारी।", "Vague promises, office politics, or sloppy, unreliable partnerships.")),
            (P("रोज़ाना शारीरिक गतिविधि और नियमित नींद की रक्षा।", "Daily physical movement and protecting fixed sleep and meal times."),
             P("थकान या गुस्से के समय बड़े आर्थिक या व्यक्तिगत निर्णय लेना।", "Making major financial or relationship decisions when tired or provoked.")),
        ]

    tr_html = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in rows)
    return (
        f'<h3 class="s">{T("रोज़मर्रा का व्यवहार: घर, माता-पिता और दूसरों के साथ", "Everyday behavior: at home, with parents &amp; with others")}</h3>'
        f'<div class="prose">'
        f'<p><strong>{T("बोलने का लहज़ा:", "Speech under stress:")}</strong> {P(sp_hi, sp_en)}</p>'
        f'<p><strong>{T("माँ और घर:", "Mother &amp; home:")}</strong> {P(mo_hi, mo_en)}</p>'
        f'<p><strong>{T("पिता और बड़े:", "Father &amp; elders:")}</strong> {P(fa_hi, fa_en)}</p>'
        f'<p><strong>{T("दोस्त और साथी:", "Friends &amp; peers:")}</strong> {P(fr_hi, fr_en)}</p>'
        f'</div>'
        f'<h3 class="s">{tb_title}</h3>'
        f'<table class="v7pb"><thead><tr><th>{T("जो सबसे अच्छा काम करता है", "What works best")}</th><th>{T("जो उल्टा असर डालता है", "What backfires")}</th></tr></thead><tbody>{tr_html}</tbody></table>'
    )


def past_turning_points(D, birth, now, P, T):
    """Surface up to 4 exact past Mahadasha shift years so the reader can verify accuracy."""
    try:
        maha = getattr(D, "maha", None) or getattr(D, "md", None)
    except Exception:
        maha = None
    pts = []
    # Walk from birth to now in 6-month steps using D.at() to detect exact Mahadasha transitions
    try:
        import datetime as dt
        cur = birth + dt.timedelta(days=180)
        prev_md = D.at(birth)[0]
        while cur < now:
            md_now = D.at(cur)[0]
            if md_now != prev_md:
                pts.append((cur.year, prev_md, md_now))
                prev_md = md_now
            cur += dt.timedelta(days=120)
    except Exception:
        pass
    if not pts:
        return ""
    items = []
    for yr, old_p, new_p in pts[-4:]:
        items.append(
            f'<li><strong>{yr}:</strong> {P(f"जीवन की दिशा में एक स्पष्ट मोड़ — एक बड़े अध्याय के समाप्त होकर नए चरण के शुरू होने का समय। इसे अपनी स्मृति से मिलाकर देखें।", f"A distinct turning point in your timeline as one multi-year chapter closed and a new focus began — check what shifted in your routine, home, or goals around {yr}.")}</li>'
        )
    return (
        f'<h3 class="s">{T("जाँचने लायक पिछले मोड़ के वर्ष", "Past turning-point years to check")}</h3>'
        f'<ul class="v7pts">{"".join(items)}</ul>'
    )


def career_learning_money(cc, cur_age, P, T):
    """Section 6 enrichment: learning style (5th), concrete fields (10th/D10), and money habit."""
    s5 = (cc.lagna + 4) % 12
    s10 = (cc.lagna + 9) % 12
    d10_asc = cc.varga("Asc", 10) % 12 if hasattr(cc, "varga") else s10
    dom_en = CAREER_DOMAINS_EN[s10]
    dom_hi = CAREER_DOMAINS_HI[s10]
    if d10_asc != s10:
        dom_en = f"{dom_en}, along with {CAREER_DOMAINS_EN[d10_asc].split(',')[0].strip()}"
        dom_hi = f"{dom_hi}, तथा {CAREER_DOMAINS_HI[d10_asc].split('、')[0].split(',')[0].strip()}"

    h2_occ = [p for p in ("Saturn", "Mars", "Rahu", "Ketu") if cc.house(p) == 2]
    h8_occ = [p for p in ("Rahu", "Saturn", "Mars", "Ketu") if cc.house(p) == 8]
    if h2_occ or h8_occ:
        mon_en = "Your chart builds wealth best through steady earned income, documented agreements, and disciplined saving—avoid high-leverage speculation, unsecured lending, or rushed shortcuts."
        mon_hi = "आपकी समृद्धि नियमित आय, लिखित समझौतों और अनुशासित बचत से सबसे मज़बूती से बनती है — जोखिम भरे शॉर्टकट, सट्टेबाज़ी या बिना लिखा-पढ़ी उधार से बचना ज़रूरी है।"
    else:
        mon_en = "Your money pattern favors steady, methodical accumulation over time—pairing regular saving in strong years with realistic budgeting keeps finances calm."
        mon_hi = "आपका आर्थिक पैटर्न समय के साथ स्थिर और व्यवस्थित बचत के पक्ष में है — अच्छे वर्षों में नियमित बचत भविष्य को सुरक्षित रखती है।"

    age_note = ""
    if cur_age < 18:
        age_note = f'<p class="note">{P(f"चूँकि वर्तमान आयु लगभग {int(cur_age)} वर्ष है, इस अध्याय को भविष्य के करियर और सीखने की दिशा के रूप में पढ़ें, अभी के तत्काल काम के रूप में नहीं।", f"Because the current age is about {int(cur_age)}, read this chapter as a guide to learning style and long-term adult career direction rather than immediate work.")}</p>'

    return (
        age_note
        + f'<h3 class="s">{T("सीखने का तरीका, अनुकूल क्षेत्र और धन की आदत", "Learning style, concrete fields &amp; money habit")}</h3>'
        + f'<div class="prose">'
        + f'<p><strong>{T("सीखने की शैली:", "How you learn best:")}</strong> {P(f"आप {LEARN_HI[s5]} के ज़रिये सबसे तेज़ी से और गहराई से सीखते हैं।", f"You absorb complex ideas best through {LEARN_EN[s5]}.")}</p>'
        + f'<p><strong>{T("अनुकूल क्षेत्र:", "Real-world fields that fit:")}</strong> {P(f"दीर्घकालिक रूप से {dom_hi} जैसे क्षेत्र आपके स्वभाव से अच्छी तरह मेल खाते हैं।", f"Over the long run, fields such as {dom_en} align naturally with your chart.")}</p>'
        + f'<p><strong>{T("धन की आदत:", "Money habit:")}</strong> {P(mon_hi, mon_en)}</p>'
        + f'</div>'
    )


_DEVA_RUN = re.compile(r"[\u0900-\u097F]+")
_TAG_SPLIT = re.compile(r"(<[^>]+>)")


def hi_to_hinglish(html_str):
    """Convert Devanagari text nodes in rendered V7 HTML into readable Roman Hinglish."""
    parts = _TAG_SPLIT.split(html_str)
    out = []
    for seg in parts:
        if not seg or seg.startswith("<"):
            out.append(seg)
            continue
        def _rep(m):
            w = m.group(0)
            res = d2l(w)
            return res.lower() if w != seg.strip()[:len(w)] else res
        converted = _DEVA_RUN.sub(_rep, seg)
        # Clean Devanagari danda (।) to period
        converted = converted.replace("।", ".")
        out.append(converted)
    return "".join(out)
