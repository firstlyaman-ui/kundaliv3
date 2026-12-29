"""Authentic, plain-language personal insights for V7 Life Book.

Uses chart factors the engine already computes (Moon birth star, close
planetary pairings, Navamsa maturity arc, 2nd/4th/5th/7th/9th/10th/11th
houses, Dashamsa career leanings, and past Mahadasha turning points) without
exposing Sanskrit jargon or astrological tables.
"""

from ..log import skipped as _skipped
import re
import datetime as dt
from ..lex import MON_HI


def _date(x, T):
    """a date with the month named in the report's language"""
    return T(f"{x.day} {MON_HI[x.month - 1]} {x.year}", x.strftime('%d %b %Y'))
from ..translit import d2l

# 27 Moon birth-star temperaments (0=Ashwini .. 26=Revati) in plain words
NAK_EN = [
    "quick-moving, independent, and eager to start fresh rather than wait around",
    "deeply feeling, creative, and protective of comfort and personal values",
    "sharp-minded, direct, proud, and determined once a goal is chosen",
    "warm, aesthetic, steady, and drawn to beauty, growth, and home comforts",
    "curious, observant, restless for variety, and quick to question surface answers",
    "intense, analytical, and forged by learning how to turn storms into clarity",
    "adaptable, strong at bouncing back, and able to bounce back and rebuild after setbacks",
    "dutiful, protective, thoughtful, and anchored by steady habits and loyalty",
    "quick to notice things, private, strategic, and quick to read unspoken motives",
    "calm and respectful, tradition-aware, proud of family roots, and drawn to respect",
    "affectionate, creative, sociable, and energized by warmth and appreciation",
    "fair-minded, reliable, structured, and happiest when promises are kept",
    "skillful, detail-oriented, clever with hands or systems, and practical",
    "imaginative, perfectionist, visually sharp, and eager to build something distinct",
    "freedom-loving, diplomatic, self-reliant, and adaptable across different circles",
    "driven, ambitious, focused, and unwilling to stop halfway on a big goal",
    "loyal, patient, organized, and able to build quiet strength through friendship",
    "protective, watchful, sharp-tongued under stress, and fiercely self-reliant",
    "deeply curious, candid, unafraid of root causes, and drawn to deep truth",
    "clear and convincing, confident, proud, and determined to win on personal terms",
    "principled, patient, enduring, and respected for quiet long-term consistency",
    "attentive, listening-first, studious, and able to absorb wisdom from mentors",
    "energetic, rhythmic, ambitious, and happiest when busy with tangible goals",
    "independent, private, analytical, and drawn to different problem-solving",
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
    "more self-assured, calm and respectful, and comfortable stepping into leadership",
    "more step-by-step, careful, and skilled at practical problem-solving",
    "more diplomatic, relationship-aware, and focused on fair balance",
    "deeper, more private, strong at bouncing back, and focused on substance over show",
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
    "disciplined schedules, mock tests, and step-by-step long-term revision",
    "independent exploration, technology, different angles, and systems thinking",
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
    # Each pairing gives the gift and the matching difficulty, so the reading stays balanced.
    pairs = [
        ("Saturn", "Ketu",
         "You carry a serious, selective streak and value depth and real reliability over surface charm. The other side is a tendency to withdraw or feel unrewarded; keep a few close people in the loop.",
         "आपमें गंभीर और चुनिंदा स्वभाव है; आप ऊपरी चमक से ज़्यादा सच्चे भरोसे और गहराई को महत्व देते हैं। दूसरा पक्ष है अलग-थलग हो जाने या मेहनत का फल न मिलने का भाव; कुछ करीबी लोगों से जुड़े रहें।"),
        ("Sun", "Rahu",
         "You have strong ambition and an independent voice. The same pairing can bring clashes with authority, a restless need for recognition, or friction with the father; steady work earns more than shortcuts.",
         "आपमें बड़ी महत्वाकांक्षा और स्वतंत्र सोच है। यही योग अधिकारियों से टकराव, पहचान की बेचैनी या पिता से मतभेद भी दे सकता है; शॉर्टकट से ज़्यादा लगातार मेहनत फल देती है।"),
        ("Moon", "Mars",
         "Your feelings and drive run hot and fast, giving courage and earning energy. The difficulty is a quick temper and blunt words when frustrated; pause before you speak.",
         "आपकी भावनाएँ और ऊर्जा तेज़ चलती हैं, जिससे साहस और कमाने की लगन मिलती है। कठिनाई है जल्दी गुस्सा और खीज में सीधे शब्द; बोलने से पहले रुकें।"),
        ("Sun", "Mercury",
         "Your mind and willpower work closely together, giving sharp analysis and convincing speech. Watch for over-criticising others or getting fixed on your own view.",
         "आपकी बुद्धि और इच्छाशक्ति साथ काम करती हैं, जिससे तेज़ विश्लेषण और प्रभावशाली बातचीत मिलती है। दूसरों की ज़्यादा आलोचना या अपनी ही राय पर अड़ जाने से बचें।"),
        ("Moon", "Jupiter",
         "You have a warm, protective instinct and a natural capacity to advise and comfort others. The risk is taking on too much for others or being over-generous.",
         "आपमें स्नेही और मार्गदर्शक स्वभाव है, जिससे आप दूसरों को सँभाल पाते हैं। जोखिम है दूसरों का बोझ ज़्यादा उठा लेना या ज़रूरत से ज़्यादा उदारता।"),
        ("Venus", "Saturn",
         "In relationships you value loyalty, maturity and staying power over short-lived excitement. It can also mean delays in marriage or a reserved way of showing affection.",
         "रिश्तों में आप क्षणिक उत्साह से अधिक वफादारी, परिपक्वता और स्थायित्व को महत्व देते हैं। इसका अर्थ विवाह में देरी या प्रेम जताने में संकोच भी हो सकता है।"),
        ("Saturn", "Rahu",
         "You can push past conventional limits through persistence. The same pairing brings periods of pressure, anxiety or obstacles from systems and officials; pace yourself and keep paperwork clean.",
         "आप लगातार प्रयास से पारंपरिक सीमाएँ पार कर सकते हैं। यही योग दबाव, चिंता या व्यवस्था और अधिकारियों से रुकावट के दौर भी लाता है; गति संतुलित रखें और कागज़ी काम साफ़ रखें।"),
        ("Jupiter", "Rahu",
         "You question inherited rules instead of accepting them blindly, which fuels original thinking. The other side is doubt about teachers and tradition, or being drawn to unusual advice; test guidance before you follow it.",
         "आप पुरानी बातों को आँख मूँदकर नहीं मानते, जिससे मौलिक सोच आती है। दूसरा पक्ष है गुरु और परंपरा पर संदेह, या अजीब सलाह की ओर खिंचाव; किसी मार्गदर्शन को मानने से पहले परखें।"),
        ("Moon", "Rahu",
         "Your imagination is strong and you sense what others want. The difficulty is a restless, easily worried mind; routines and enough sleep keep it steady.",
         "आपकी कल्पना तेज़ है और आप दूसरों की चाह भाँप लेते हैं। कठिनाई है बेचैन और जल्दी चिंतित मन; नियमित दिनचर्या और पूरी नींद इसे स्थिर रखती है।"),
        ("Moon", "Saturn",
         "You are emotionally steady under pressure and take responsibility seriously. The other side is low moods and holding feelings in; talk things through with someone you trust.",
         "दबाव में भी आप भावनात्मक रूप से स्थिर रहते हैं और जिम्मेदारी गंभीरता से लेते हैं। दूसरा पक्ष है उदासी और भावनाएँ भीतर रखना; किसी भरोसेमंद से बात करें।"),
        ("Moon", "Ketu",
         "You have strong intuition and a detached calm in a crisis. The difficulty is feeling unsettled or cut off at times; grounding habits help.",
         "आपमें गहरी अंतर्ज्ञान शक्ति और संकट में शांत रहने की क्षमता है। कठिनाई है कभी-कभी बेचैनी या अकेलेपन का भाव; ज़मीन से जुड़ी आदतें मदद करती हैं।"),
        ("Mars", "Saturn",
         "You can work long and hard at difficult tasks. The same pairing brings frustration when effort is blocked, and a need for care with machines, vehicles and injuries.",
         "आप कठिन काम में लंबी मेहनत कर सकते हैं। यही योग मेहनत रुकने पर खीज, और मशीन, वाहन व चोट के मामले में सावधानी की ज़रूरत भी देता है।"),
        ("Mars", "Rahu",
         "You have bold energy and act fast. The difficulty is impulsiveness and risk-taking; think twice before sudden moves.",
         "आपमें साहसी ऊर्जा है और आप तेज़ी से कदम उठाते हैं। कठिनाई है जल्दबाज़ी और जोखिम उठाना; अचानक कदम से पहले दो बार सोचें।"),
    ]
    found = []
    for p1, p2, en, hi in pairs:
        if p1 in pos and p2 in pos and _orb(pos[p1], pos[p2]) <= 10.5:
            found.append((_orb(pos[p1], pos[p2]), en, hi))
    return [(en, hi) for _o, en, hi in sorted(found, key=lambda x: x[0])][:2]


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
        sp_en = "Your natural speaking tone is composed and clear and convincing, though you can go quiet when you feel unheard rather than arguing loudly."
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
        fr_en = "You warm up well in fair, two-way friendships and thrive around people who match your honesty and reliability."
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
    """Exact Mahadasha changes in the past (from the dasha table itself), each with a plain note of what the new period is about."""
    try:
        from ..engine import PL_HI
        from .lifebook import PLANET_EN, PLANET_HI
        pts, prev = [], None
        for a, b, k in sorted(D.lv[1]):
            if prev is not None and birth < a < now:
                pts.append((a, prev, k[0]))
            prev = k[0]
    except Exception:
        _skipped()
        return ""
    if not pts:
        return ""
    from .report_v7 import MON_HI, MON_EN
    items = []
    for a, old_p, new_p in pts[-4:]:
        when = T(f"{MON_HI[a.month - 1]} {a.year}", f"{MON_EN[a.month - 1][:3]} {a.year}")
        items.append(
            f'<li><strong>{when}:</strong> ' + P(
                f"{PL_HI.get(old_p, old_p)} का बड़ा अध्याय समाप्त हुआ और {PL_HI.get(new_p, new_p)} का शुरू हुआ — {PLANET_HI.get(new_p, '')}। इसे अपनी स्मृति से मिलाकर देखें।",
                f"The long {old_p} period ended and the {new_p} period began — {PLANET_EN.get(new_p, '')}. Check what changed in your life around then.") + '</li>')
    return (
        f'<h3 class="s">{T("जाँचने लायक पिछले मोड़ के वर्ष", "Past turning points to check")}</h3>'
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
        mon_en = "Your chart builds wealth best through steady earned income, documented agreements, and disciplined saving—avoid high-leverage risky bets, unsecured lending, or rushed shortcuts."
        mon_hi = "आपकी समृद्धि नियमित आय, लिखित समझौतों और अनुशासित बचत से सबसे मज़बूती से बनती है — जोखिम भरे शॉर्टकट, सट्टेबाज़ी या बिना लिखा-पढ़ी उधार से बचना ज़रूरी है।"
    else:
        mon_en = "Your money pattern favors steady, step-by-step accumulation over time—pairing regular saving in strong years with realistic budgeting keeps finances calm."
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
        converted = converted.replace("।", ".")
        for _a, _b in (
            ("svaabhaavik", "natural"), ("varshon", "saalon"), ("varsh", "saal"),
            ("samay", "time"), ("vyavasthit", "organized"), ("parivaar", "family"),
            ("nirnay", "decision"), ("anushaasit", "disciplined"), ("prayaas", "effort"),
            ("bhavishya", "future"), ("shikshaa", "padhai"), ("svaasthya", "health"),
            ("vyavahaar", "behavior"), ("sampatti", "property"), ("yaatraa", "travel"),
            ("savaad", "baatchit"), ("samvaad", "baatchit"), ("chintaa", "tension"),
            ("vishleshanaatmak", "analytical"), ("saamaajik", "social"), ("salaah", "advice"),
        ):
            converted = re.sub(r"\b" + _a + r"\b", _b, converted, flags=re.I)
        out.append(converted)
    return "".join(out)


# ---- book-inspired plain-language additions for V7 Life Book ----
_LUCKY_NUM = {"Sun": 1, "Moon": 2, "Jupiter": 3, "Mercury": 5, "Venus": 6, "Saturn": 8, "Mars": 9}
_LUCKY_DIR = {
    "Sun": ("पूर्व", "East"), "Moon": ("उत्तर-पश्चिम", "North-West"), "Mars": ("दक्षिण", "South"),
    "Mercury": ("उत्तर", "North"), "Jupiter": ("उत्तर-पूर्व", "North-East"),
    "Venus": ("दक्षिण-पूर्व", "South-East"), "Saturn": ("पश्चिम", "West"),
}
_LUCKY_COL = {
    "Sun": ("सुनहरा, नारंगी", "Warm gold, saffron"), "Moon": ("सफेद, हल्का नीला", "White, soft cream"),
    "Mars": ("लाल, मूँगा", "Coral, muted red"), "Mercury": ("हरा", "Green"),
    "Jupiter": ("पीला, केसरिया", "Yellow, ochre"), "Venus": ("क्रीम, हल्का गुलाबी", "Cream, pastel"),
    "Saturn": ("गहरा नीला, स्लेटी", "Deep blue, slate"),
}
_LUCKY_DAY = {
    "Sun": ("रविवार", "Sunday"), "Moon": ("सोमवार", "Monday"), "Mars": ("मंगलवार", "Tuesday"),
    "Mercury": ("बुधवार", "Wednesday"), "Jupiter": ("गुरुवार", "Thursday"),
    "Venus": ("शुक्रवार", "Friday"), "Saturn": ("शनिवार", "Saturday"),
}
_SIGN_LORD = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]


def partnership_and_market(cc, cur_age, P, T):
    """book-style solo vs. business partnership + share-market/risky bets tendencies (adults 18+ only)."""
    if cur_age < 18:
        return ""
    h7 = [p for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu") if cc.house(p) == 7]
    h5 = [p for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu") if cc.house(p) == 5]
    h8 = [p for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu") if cc.house(p) == 8]

    if any(p in h7 for p in ("Saturn", "Ketu", "Rahu", "Mars")):
        part_en = "In business partnerships, clear written roles, transparent accounts, and explicit exit terms are a must-have. You tend to work best when you hold clear operational control rather than informal handshake partnerships."
        part_hi = "व्यावसायिक साझेदारी में लिखित भूमिकाएँ, पारदर्शी हिसाब और स्पष्ट शर्तें अनिवार्य हैं। अनौपचारिक साझेदारी के बजाय जहाँ आपका स्पष्ट नियंत्रण हो, वहाँ आप बेहतर परिणाम देते हैं।"
    else:
        part_en = "Well-chosen partnerships with reliable, complementary people can expand your reach—still, always keep financial terms written and reviewed calmly."
        part_hi = "भरोसेमंद और पूरक कौशल वाले साझेदारों के साथ काम करने से विस्तार मिल सकता है — फिर भी आर्थिक शर्तें हमेशा लिखित रखें।"

    if any(p in h5 for p in ("Rahu", "Ketu", "Saturn")) or any(p in h8 for p in ("Rahu", "Mars", "Saturn")):
        mkt_en = "On the share market and risky bets: fast short-term trading, high-leverage bets, or acting on tips tends to bring unnecessary stress. Long-term, disciplined investing in assets you understand fits your chart far better. (Not financial advice.)"
        mkt_hi = "शेयर बाज़ार और सट्टेबाज़ी पर: तेज़ शॉर्ट-टर्म ट्रेडिंग, उधार लेकर दाँव लगाना या अफवाहों पर निवेश तनाव दे सकता है। समझे हुए साधनों में शांत, दीर्घकालिक निवेश आपके लिए कहीं बेहतर है। (आर्थिक सलाह नहीं।)"
    else:
        mkt_en = "On the share market and investing: step-by-step research and patient long-term slow steady growth suit you better than emotional chasing of quick gains. Always diversify and keep an emergency reserve first. (Not financial advice.)"
        mkt_hi = "शेयर बाज़ार और निवेश पर: जल्दबाज़ी में तुरंत मुनाफे के पीछे भागने के बजाय शांत शोध और दीर्घकालिक निवेश अधिक अनुकूल रहता है। हमेशा आपातकालीन बचत पहले रखें। (आर्थिक सलाह नहीं।)"

    return (
        f'<h3 class="s">{T("व्यापार साझेदारी और निवेश का रुख", "Business partnerships &amp; market temperament")}</h3>'
        f'<div class="prose">'
        f'<p><strong>{T("साझेदारी:", "Partnerships:")}</strong> {P(part_hi, part_en)}</p>'
        f'<p><strong>{T("बाज़ार और निवेश:", "Markets &amp; investing:")}</strong> {P(mkt_hi, mkt_en)}</p>'
        f'</div>'
    )


def social_and_competition(cc, cur_age, P, T):
    """book-style Friends/Social Image (11th) and Competition/Disputes (6th) in plain words."""
    h6 = [p for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu") if cc.house(p) == 6]
    h11 = [p for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu") if cc.house(p) == 11]

    if any(p in h6 for p in ("Mars", "Saturn", "Sun", "Rahu")):
        comp_en = "You have natural grit in competitive settings, exams, and tough disputes—you rarely back down easily. Keep documentation clean and avoid letting pride drag out avoidable arguments."
        comp_hi = "प्रतियोगिता, परीक्षा और कठिन चुनौतियों में आपका हौसला मज़बूत रहता है — आप आसानी से पीछे नहीं हटते। कागज़ात साफ रखें और अनावश्यक विवादों को स्वाभिमान का मुद्दा न बनने दें।"
    else:
        comp_en = "You handle rivalry and friction best through calm preparation, steady diplomacy, and clear records rather than open fights."
        comp_hi = "प्रतिस्पर्धा और मतभेद को आप सीधी टकराहट के बजाय शांत तैयारी, संतुलन और स्पष्ट कागज़ी व्यवस्था से बेहतर संभालते हैं।"

    if h11:
        soc_en = "Networks, groups, and social reputation play an active role in your opportunities—investing in a few trustworthy, long-term friendships pays back over decades."
        soc_hi = "मित्र-मंडली, संपर्क और सामाजिक छवि आपके अवसरों में महत्वपूर्ण भूमिका निभाती है — कुछ सच्चे और टिकाऊ रिश्तों को समय देना लंबे समय में बड़ा सहारा बनता है।"
    else:
        soc_en = "Your social image grows quietly through reliability and consistent work rather than loud self-promotion; a small, sincere circle suits you best."
        soc_hi = "आपकी सामाजिक छवि शोर-शराबे से नहीं, बल्कि विश्वसनीयता और शांत काम से बनती है; छोटा और सच्चा दायरा आपके लिए सबसे अनुकूल है।"

    return (
        f'<h3 class="s">{T("मित्र, सामाजिक छवि और प्रतिस्पर्धा", "Friends, social image &amp; handling competition")}</h3>'
        f'<div class="prose">'
        f'<p><strong>{T("सामाजिक दायरा:", "Friends &amp; reputation:")}</strong> {P(soc_hi, soc_en)}</p>'
        f'<p><strong>{T("प्रतिस्पर्धा और विवाद:", "Competition &amp; disputes:")}</strong> {P(comp_hi, comp_en)}</p>'
        f'</div>'
    )


def mind_and_routine(cc, P, T):
    """book-style Mind, Anger & Daily Routine block for Section 9 (Health and wellbeing)."""
    m_sign = int((getattr(cc, "pos", {}).get("Moon", 0) % 360.0) // 30) % 12
    # Fire (0,4,8), Earth (1,5,9), Air (2,6,10), Water (3,7,11)
    elem = m_sign % 4
    if elem == 0:
        ang_en = "Stress shows up as quick heat, impatience, or wanting an instant fix. Physical movement (a brisk walk or sport) cools the mind faster than sitting still and brooding."
        ang_hi = "तनाव आने पर जल्दी गर्मी, अधीरता या तुरंत समाधान चाहने की प्रवृत्ति दिखती है। चुप बैठकर सोचने से ज़्यादा तेज़ सैर या खेल मन को जल्दी शांत करता है।"
    elif elem == 1:
        ang_en = "Stress tends to build slowly until you dig in stubbornly or feel physically sluggish. Regular meals, sunlight, and breaking big tasks into small daily steps keep mood steady."
        ang_hi = "तनाव धीरे-धीरे जमा होता है और फिर ज़िद या शारीरिक सुस्ती के रूप में दिखता है। समय पर भोजन, धूप और काम को छोटे हिस्सों में बाँटना मन को हल्का रखता है।"
    elif elem == 2:
        ang_en = "Stress shows up as racing thoughts, over-analysis, and late-night screen scrolling. Writing worries onto paper and shutting screens 45 minutes before bed protects sleep."
        ang_hi = "तनाव आने पर विचार तेज़ी से घूमते हैं और रात को नींद प्रभावित होती है। चिंता को कागज़ पर लिखना और सोने से 45 मिनट पहले स्क्रीन बंद करना सबसे कारगर है।"
    else:
        ang_en = "Stress is felt deeply and quietly—often affecting appetite, stomach comfort, or sleep before you speak about it. Calm mealtimes and one safe person to talk to make a big difference."
        ang_hi = "तनाव भीतर गहराई से महसूस होता है — अक्सर बोलने से पहले ही भूख, पाचन या नींद पर असर दिखता है। शांत भोजन और एक भरोसेमंद श्रोता बड़ा सहारा बनते हैं।"

    return (
        f'<h3 class="s">{T("मन, गुस्सा और दैनिक दिनचर्या", "Mind, stress triggers &amp; daily routine")}</h3>'
        f'<div class="prose"><p>{P(ang_hi, ang_en)}</p></div>'
    )


def lucky_strip(cc, P, T):
    """book-style traditional Lucky Numbers, Colours, Days & Direction 4-card strip (non-guarantee)."""
    lagna_lord = _SIGN_LORD[cc.lagna % 12]
    m_sign = int((getattr(cc, "pos", {}).get("Moon", 0) % 360.0) // 30) % 12
    moon_lord = _SIGN_LORD[m_sign]
    lords = [lagna_lord] + ([moon_lord] if moon_lord != lagna_lord else [])

    nums = ", ".join(str(_LUCKY_NUM[p]) for p in lords if p in _LUCKY_NUM)
    cols_hi = " / ".join(_LUCKY_COL[p][0] for p in lords if p in _LUCKY_COL)
    cols_en = " / ".join(_LUCKY_COL[p][1] for p in lords if p in _LUCKY_COL)
    days_hi = ", ".join(_LUCKY_DAY[p][0] for p in lords if p in _LUCKY_DAY)
    days_en = ", ".join(_LUCKY_DAY[p][1] for p in lords if p in _LUCKY_DAY)
    dirs_hi = ", ".join(_LUCKY_DIR[p][0] for p in lords if p in _LUCKY_DIR)
    dirs_en = ", ".join(_LUCKY_DIR[p][1] for p in lords if p in _LUCKY_DIR)

    return (
        f'<h3 class="s">{T("पारंपरिक अनुकूल संकेत (केवल जानकारी)", "Traditional favourable cues (information only)")}</h3>'
        f'<div class="v7lucky">'
        f'<div><span>{T("अनुकूल अंक", "Numbers")}</span><b>{nums}</b></div>'
        f'<div><span>{T("रंग", "Colours")}</span><b>{T(cols_hi, cols_en)}</b></div>'
        f'<div><span>{T("दिन", "Days")}</span><b>{T(days_hi, days_en)}</b></div>'
        f'<div><span>{T("दिशा", "Direction")}</span><b>{T(dirs_hi, dirs_en)}</b></div>'
        f'</div>'
        f'<p class="lb-d">{P("ये अंक, रंग, दिन और दिशा पारंपरिक ज्योतिष पहचान पर आधारित केवल सामान्य सुझाव हैं, कोई गारंटी नहीं।", "These numbers, colours, days and directions are traditional associations only — simple cultural cues, never a guarantee.")}</p>'
    )


def toc_block(T):
    """book-inspired clickable 2-column Table of Contents for V7 Life Book."""
    items = [
        ("janma_h", "1", "जन्म विवरण और समय की जाँच", "Birth details & time check"),
        ("you_h", "2", "आप कौन हैं और आपका व्यवहार", "Who you are & everyday behavior"),
        ("past_h", "3", "अब तक की कहानी", "The story so far"),
        ("present_h", "4", "जीवन का यह अध्याय", "This chapter of your life"),
        ("hardtimes_h", "4b", "कठिन समय में (व्यावहारिक साथी)", "When times are hard"),
        ("future_h", "5", "आगे के वर्ष", "The years ahead"),
        ("career_h", "6", "काम, सीखना और धन", "Work, learning and money"),
        ("marriage_h", "7", "प्रेम, विवाह और रिश्ते", "Love, marriage and relationships"),
        ("family_h", "8", "परिवार, मित्र और प्रतिस्पर्धा", "Family, friends and competition"),
        ("health_h", "9", "स्वास्थ्य, मन और दिनचर्या", "Health, mind and daily routine"),
        ("home_h", "10", "घर और संपत्ति", "Home and property"),
        ("travel_h", "11", "यात्रा और विदेश", "Travel and life abroad"),
        ("peace_h", "12", "भीतरी शांति और आध्यात्म", "Inner peace and spiritual growth"),
        ("timing_h", "13", "आगे के अनुकूल महीने", "Favourable months ahead"),
        ("remedies_h", "14", "सादे अभ्यास और पारंपरिक संकेत", "Simple practices & cues"),
        ("feedback_h", "15", "क्या सच लगा", "What felt true"),
        ("verify_h", "16", "बीते वर्षों की जाँच", "A check of past years"),
        ("appendix_h", "17", "परिशिष्ट: तालिकाएँ", "Appendix: tables"),
        ("method_h", "18", "यह पुस्तक कैसे बनी", "How this book was written"),
    ]
    links = "".join(f'<a href="#{hid}"><b>{num}</b><span>{T(hi, en)}</span></a>' for hid, num, hi, en in items)
    return (
        f'<nav class="v7toc" aria-label="Contents">'
        f'<div class="v7toc-h">{T("विषय-सूची", "Contents")}</div>'
        f'<div class="v7toc-grid">{links}</div>'
        f'</nav>'
    )


def five_year_grid(years, now, P, T):
    """plain/detail-inspired plain-word 5-Year At-a-Glance summary table."""
    upcoming = [y for y in (years or []) if y.get("start") and y["start"].year >= now.year][:5]
    if not upcoming:
        return ""
    rows = []
    for y in upcoming:
        yr = y["start"].year
        age = y.get("age", "")
        g = (y.get("g") or {}).get("grade", "mixed")
        if g == "strong":
            tag = f'<span class="v7tag-g">{T("अच्छा / खुला", "Good / open")}</span>'
            tip = P("नए कदम, सीखने और बचत बढ़ाने के लिए अच्छा वर्ष।", "Good year to build skills, start steady plans, and save.")
        elif g == "weak":
            tag = f'<span class="v7tag-s">{T("धीमे चलें", "Go slow")}</span>'
            tip = P("धैर्य, स्वास्थ्य, नींद और खर्च पर नियंत्रण रखें; बड़े जोखिम टालें।", "Protect sleep, health, and cash; avoid big rushed risks.")
        else:
            tag = f'<span class="v7tag-m">{T("मिला-जुला", "Balanced")}</span>'
            tip = P("नियमित मेहनत से स्थिर प्रगति; बड़े फैसलों में जाँच-परख करें।", "Steady progress through daily effort; double-check big choices.")
        rows.append(f'<tr><td><strong>{yr}</strong> ({T("आयु", "Age")} {age})</td><td>{tag}</td><td>{tip}</td></tr>')
    return (
        f'<h3 class="s">{T("अगले 5 साल एक नज़र में", "Next 5 years at a glance")}</h3>'
        f'<table class="v7grid"><thead><tr>'
        f'<th style="width:24%">{T("वर्ष", "Year")}</th>'
        f'<th style="width:22%">{T("स्वर", "Tone")}</th>'
        f'<th style="width:54%">{T("क्या ध्यान रखें", "Simple focus")}</th>'
        f'</tr></thead><tbody>{"".join(rows)}</tbody></table>'
    )


def partner_match_block(match, P, T):
    """detail-inspired plain-language Partner Compatibility block (shown only when partner is entered)."""
    if not match or not isinstance(match, dict):
        return ""
    tot = (match.get("score") or {}).get("total")
    pname = match.get("partner_name") or "Partner"
    if tot is None:
        return ""
    if tot >= 25:
        lvl_hi, lvl_en = "बहुत अच्छा पारंपरिक मेल", "a strong traditional match"
    elif tot >= 18:
        lvl_hi, lvl_en = "अच्छा और संतुलित मेल", "a workable, balanced match"
    else:
        lvl_hi, lvl_en = "साधारण मेल — आपसी समझ और संवाद पर अतिरिक्त ध्यान उपयोगी है", "a modest traditional score — clear communication and shared values matter extra"

    mm = match.get("mangal_match", "neither")
    if mm == "both":
        mg_hi, mg_en = "मंगल स्थिति दोनों में समान है, इसलिए यह संतुलित मानी जाती है।", "Mars placement is balanced across both charts."
    elif mm == "one":
        mg_hi, mg_en = "एक कुंडली में मंगल प्रभाव अधिक है — यह कोई डर या रुकावट नहीं, केवल बातचीत में धैर्य और सम्मान का संकेत है।", "One chart carries stronger Mars energy — not a reason to fear, simply a reminder to keep tone calm during disagreements."
    else:
        mg_hi, mg_en = "दोनों कुंडलियों में मंगल से कोई विशेष दबाव नहीं दिखता।", "Neither chart shows extra Mars friction."

    return (
        f'<h3 class="s">{T(f"साथी मिलान ({pname})", f"Partner compatibility ({pname})")}</h3>'
        f'<div class="prose">'
        f'<p>{P(f"पारंपरिक 36-गुण मिलान में अंक <strong>{tot}/36</strong> हैं — यह {lvl_hi} दर्शाता है। {mg_hi}", f"On the traditional 36-point compatibility scale, the score is <strong>{tot}/36</strong> — {lvl_en}. {mg_en}")}</p>'
        f'<p class="lb-d">{P("याद रखें: अंक केवल शुरुआती संकेत हैं; वास्तविक रिश्ते की मजबूती आपसी सम्मान, ईमानदारी और रोज़ के व्यवहार से बनती है।", "Remember: a score is only a starting note. Real relationship strength comes from mutual respect, honesty, and everyday kindness.")}</p>'
        f'</div>'
    )


# ---------------- V7.2 Plain-Language Cards (Strength, Yoga Activation, Goal Windows, Pratyantar+Sky, Numerology) ----------------
_HOUSE_LIFE_EN = {
    1: "self-confidence & health", 2: "speech & family savings", 3: "courage & communication",
    4: "home & peace of mind", 5: "learning & creativity", 6: "daily routine & problem-solving",
    7: "partnerships & public dealing", 8: "research & deep resilience", 9: "higher learning & luck",
    10: "career & responsibility", 11: "gains & social circle", 12: "rest, travel & inner reflection",
}
_HOUSE_LIFE_HI = {
    1: "आत्मविश्वास और सेहत", 2: "वाणी और परिवार की बचत", 3: "साहस और संवाद",
    4: "घर और मन की शांति", 5: "पढ़ाई और रचनात्मकता", 6: "दिनचर्या और समस्या-समाधान",
    7: "साझेदारी और लोगों से व्यवहार", 8: "गहरा शोध और धैर्य", 9: "उच्च शिक्षा और भाग्य",
    10: "करियर और ज़िम्मेदारी", 11: "लाभ और मित्र-मंडली", 12: "आराम, यात्रा और आत्म-चिंतन",
}

def strength_and_avastha_card(tech, lg, P, T):
    sb = (tech or {}).get("shadbala") or {}
    plns = sorted(sb.get("planets") or [], key=lambda x: x.get("ratio", 0), reverse=True)
    hses = sorted(sb.get("houses") or [], key=lambda x: x.get("rupa", 0), reverse=True)
    avs = (tech or {}).get("avasthas") or []
    prime = [a["planet"] for a in avs if a.get("is_prime")]
    bits = []
    if plns:
        top2 = " & ".join(lg.pl(x["planet"]) for x in plns[:2])
        top2_hi = " और ".join(lg.pl(x["planet"]) for x in plns[:2])
        h3_en = ", ".join(_HOUSE_LIFE_EN.get(x["house"], f"House {x['house']}") for x in hses[:3]) if hses else ""
        h3_hi = ", ".join(_HOUSE_LIFE_HI.get(x["house"], f"भाव {x['house']}") for x in hses[:3]) if hses else ""
        line_en = f"Your strongest planets (by Shadbala, the classical six-fold strength measure) are <b>{top2}</b>."
        line_hi = f"षड्बल के अनुसार आपके सबसे मज़बूत ग्रह <b>{top2_hi}</b> हैं।"
        if h3_en:
            line_en += f" Your strongest life areas (house strength) are <b>{h3_en}</b>."
            line_hi += f" आपके सबसे मज़बूत जीवन क्षेत्र <b>{h3_hi}</b> हैं।"
        bits.append(f"<p>{P(line_hi, line_en)}</p>")
    if prime:
        pr_str = ", ".join(lg.pl(x) for x in prime[:3])
        bits.append(
            f'<p>{P(f"सक्रिय अवस्था (युवा अवस्था): <b>{pr_str}</b> इस समय सीधे और स्पष्ट परिणाम देने की स्थिति में हैं।", f"Most active planets (in their prime, the Yuva Avastha): <b>{pr_str}</b> sit in prime maturity, so their qualities show clearly and steadily.")}</p>'
        )
    if not bits:
        return ""
    return (
        f'<div class="auth-card"><h4>{T("मज़बूत ग्रह और जीवन क्षेत्र", "Strongest planets &amp; life areas")}</h4>'
        + "".join(bits)
        + f'<p class="small">{T("पूरा षड्बल, भावबल और अवस्था विवरण परिशिष्ट में देखें।", "See full Shadbala, Bhavabala &amp; Avastha tables in the Appendix.")}</p></div>'
    )


# the planet whose period brings each named yoga forward (by the yoga's id, so it works in every language)
_YOGA_LORD = (("ruchaka", "Mars"), ("bhadra", "Mercury"), ("hamsa", "Jupiter"), ("malavya", "Venus"), ("sasa", "Saturn"),
              ("gaja_kesari", "Jupiter"), ("budha_aaditya", "Mercury"), ("chandra_mangala", "Moon"))


def yoga_activation_block(tech, D, birth, now, lg, P, T):
    yogas = (tech or {}).get("yogas") or []
    if not yogas:
        return ""
    # Map planet names appearing in yoga titles/descriptions to upcoming/current Mahadasha or Antardasha
    spans = []
    lv = getattr(D, "lv", None)
    if isinstance(lv, dict) and lv.get(1) is not None:
        # the report's Dasha object: level 1 holds (start, end, (maha,)), level 2 holds (start, end, (maha, antar))
        for s_, e_, k in lv.get(1) or []:
            if e_ >= now:
                spans.append((k[0], s_, e_, "Mahadasha", "महादशा"))
        for s_, e_, k in lv.get(2) or []:
            if e_ >= now and s_ <= now + dt.timedelta(days=365 * 14):
                spans.append((k[1], s_, e_, "Antardasha", "अंतर्दशा"))
        D = None
    try:
        for md in (D or []):
            if not isinstance(md, (list, tuple)) or len(md) < 4: continue
            md_l, md_s, md_e, ads = md[0], md[1], md[2], md[3]
            if md_e >= now:
                spans.append((md_l, md_s, md_e, "Mahadasha", "महादशा"))
            for ad in (ads or []):
                if not isinstance(ad, (list, tuple)) or len(ad) < 3: continue
                ad_l, ad_s, ad_e = ad[0], ad[1], ad[2]
                if ad_e >= now and ad_s <= now + dt.timedelta(days=365 * 14):
                    spans.append((ad_l, ad_s, ad_e, "Antardasha", "अंतर्दशा"))
    except Exception:
        _skipped()
        spans = []

    rows = []
    for y in yogas[:6]:
        name = y.get("name") or y.get("id") or ""
        desc = (y.get("desc") or "").strip()
        if len(desc) > 130:
            desc = desc[:127].rsplit(" ", 1)[0] + "..."
        win_txt = T("प्रमुख जीवन-चरणों में सक्रिय", "Active across key Dasha windows")
        yid = str(y.get("id") or "").lower()
        lord = next((p for k_, p in _YOGA_LORD if k_ in yid), None)
        for pln in ((lord,) if lord else ("Jupiter", "Venus", "Mercury", "Sun", "Moon", "Mars", "Saturn", "Rahu", "Ketu")):
            if lord or pln.lower() in (name + " " + desc).lower():
                hit = next((s for s in spans if s[0] == pln), None)
                if hit:
                    win_txt = f"{lg.pl(pln)} {T(hit[4], hit[3])} ({hit[1].year}–{hit[2].year})"
                break
        rows.append(f"<li><b>{name}</b> — {desc or T('सकारात्मक सहयोग योग', 'Supportive chart combination')} <em>[{win_txt}]</em></li>")
    return (
        f'<div class="auth-card"><h4>{T("सकारात्मक योग और उनके सक्रिय होने का समय", "Key Strength Yogas &amp; When They Activate")}</h4>'
        f'<ul class="pts">{"".join(rows)}</ul></div>'
    )


def goal_windows_block(allw, cur_age, P, T):
    if not allw:
        return ""
    is_minor = (cur_age is not None and cur_age < 16)
    if is_minor:
        cats = [
            ("study", "पढ़ाई और परीक्षाएँ", "Study &amp; Exams"),
            ("career", "कौशल और रुचियाँ", "Skills &amp; Interests"),
            ("wealth", "अच्छी आदतें और अनुशासन", "Focus &amp; Discipline"),
            ("home", "घर और परिवार का सहयोग", "Home &amp; Family Support"),
        ]
    else:
        cats = [
            ("career", "करियर और कामकाज", "Career &amp; Work"),
            ("wealth", "धन और बचत", "Money &amp; Savings"),
            ("property", "घर और संपत्ति", "Home &amp; Property"),
            ("marriage", "रिश्ते और साझेदारी", "Relationships &amp; Marriage"),
            ("study", "सीखना और विस्तार", "Learning &amp; Growth"),
        ]
    rows = []
    for k, hi_lbl, en_lbl in cats:
        ws = [w for w in (allw.get(k) or []) if not w.get("past")]
        if not ws:
            continue
        best = sorted(ws, key=lambda x: x.get("score", 0), reverse=True)[:2]
        from .report_v7 import MON_EN
        _m = lambda d: T(f"{MON_HI[d.month - 1]} {d.year}", f"{MON_EN[d.month - 1][:3]} {d.year}")
        w_str = ", ".join(f"{_m(w['start'])}–{_m(w['end'])}" for w in best)
        rows.append(f"<tr><td><b>{T(hi_lbl, en_lbl)}</b></td><td>{w_str}</td></tr>")
    if not rows:
        return ""
    return (
        f'<div class="auth-card"><h4>{T("लक्ष्य के अनुसार सबसे अच्छे समय", "Best Windows by Life Goal")}</h4>'
        f'<p class="small">{P("दशा और गोचर के आधार पर अगले वर्षों में काम करने के लिए सबसे सहायक खिड़कियाँ:", "Supportive upcoming windows mapped from your Dasha and transits:")}</p>'
        f'<table class="v7tb"><thead><tr><th>{T("जीवन क्षेत्र", "Goal Area")}</th><th>{T("अनुकूल समय", "Supportive Window")}</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    )


def pratyantar_and_sky_block(tech, lg, P, T):
    pr = (tech or {}).get("pratyantar") or []
    sky = (tech or {}).get("sky_today") or []
    if not pr and not sky:
        return ""
    bits = []
    if pr:
        prows = []
        for x in pr[:8]:
            prows.append(
                f"<tr><td>{lg.pl(x['md'])} – {lg.pl(x['ad'])} – <b>{lg.pl(x['pd'])}</b></td>"
                f"<td>{_date(x['start'], T)} – {_date(x['end'], T)}</td></tr>"
            )
        bits.append(
            f'<h4>{T("अगले 12–14 महीनों की सूक्ष्म दशा (प्रत्यंतर)", "Next 12–14 Months Sub-Periods (Pratyantar Dasha)")}</h4>'
            f'<p class="small">{P("महीने-दर-महीने छोटे चरण, ताकि आप अपने काम की योजना आराम से बना सकें।", "Month-by-month sub-periods so you can pace work, rest, and decisions calmly.")}</p>'
            f'<table class="v7tb"><thead><tr><th>{T("दशा चरण", "Period")}</th><th>{T("तारीख़ें", "Dates")}</th></tr></thead><tbody>{"".join(prows)}</tbody></table>'
        )
    if sky:
        srows = []
        for s in sky:
            r_tag = f" ({T('वक्री', 'R')})" if s.get("retro") else ""
            srows.append(
                f"<tr><td><b>{lg.pl(s['planet'])}</b>{r_tag}</td>"
                f"<td>{lg.sg(s['sign'])} · {s['deg']}°</td>"
                f"<td>{T('लग्न से ' + str(s['house_lagna']) + 'वाँ', 'House ' + str(s['house_lagna']) + ' (Lagna)')} / {T('राशि से ' + str(s['house_moon']) + 'वाँ', 'H' + str(s['house_moon']) + ' (Moon)')}</td></tr>"
            )
        bits.append(
            f'<h4 style="margin-top:10px">{T("आज का आकाश (दोपहर 12 बजे, भारतीय समय)", "Today’s Sky (12:00 IST, UTC+05:30)")}</h4>'
            f'<table class="v7tb"><thead><tr><th>{T("ग्रह", "Planet")}</th><th>{T("राशि · अंश", "Sign · Deg")}</th><th>{T("कुंडली में स्थान", "House Position")}</th></tr></thead><tbody>{"".join(srows)}</tbody></table>'
        )
    return '<div class="auth-card">' + "".join(bits) + '</div>'


_NUM_PLANET_EN = {1: "Sun (leadership & initiative)", 2: "Moon (empathy & teamwork)", 3: "Jupiter (learning & guidance)",
                  4: "Rahu (original thinking & detail)", 5: "Mercury (communication & adaptability)", 6: "Venus (harmony, comfort & care)",
                  7: "Ketu (quiet focus & depth)", 8: "Saturn (patience & steady effort)", 9: "Mars (energy & courage)"}
_NUM_PLANET_HI = {1: "सूर्य (नेतृत्व और पहल)", 2: "चंद्र (संवेदनशीलता और सहयोग)", 3: "गुरु (सीखना और मार्गदर्शन)",
                  4: "राहु (नया दृष्टिकोण और बारीकी)", 5: "बुध (संवाद और लचीलापन)", 6: "शुक्र (संतुलन, कला और देखभाल)",
                  7: "केतु (शांत एकाग्रता और गहराई)", 8: "शनि (धैर्य और निरंतर मेहनत)", 9: "मंगल (ऊर्जा और साहस)"}

def _droot(n):
    while n > 9:
        n = sum(int(c) for c in str(n))
    return n

def numerology_card(birth, P, T):
    if not birth:
        return ""
    mulank = _droot(birth.day)
    bhagyank = _droot(sum(int(c) for c in f"{birth.day:02d}{birth.month:02d}{birth.year:04d}"))
    return (
        f'<div class="auth-card"><h4>{T("वैदिक अंक-संकेत (मूलांक और भाग्यांक)", "Vedic Numerology Snapshot (Mulank &amp; Bhagyank)")}</h4>'
        f'<p>{P(f"<b>मूलांक {mulank}:</b> {_NUM_PLANET_HI[mulank]} — रोज़मर्रा के स्वभाव का संकेत।<br><b>भाग्यांक {bhagyank}:</b> {_NUM_PLANET_HI[bhagyank]} — लंबे जीवन-पथ की दिशा।", f"<b>Birth Number (Mulank) {mulank}:</b> {_NUM_PLANET_EN[mulank]} — everyday natural style.<br><b>Life-Path Number (Bhagyank) {bhagyank}:</b> {_NUM_PLANET_EN[bhagyank]} — broader life rhythm.")}</p>'
        f'<p class="small">{P("अंक-ज्योतिष केवल एक हल्का पूरक संकेत है; मुख्य आधार आपकी जन्म-कुंडली ही है।", "Numerology is a light traditional companion note; your birth chart remains the primary basis.")}</p></div>'
    )
