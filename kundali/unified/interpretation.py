"""Original, deterministic topic readings from calculated chart facts.

Traditional framework, not a predictive model: Mantresvara, Phaladeepika,
chapter 15 (especially 1–3 and 9: house, ruler, occupants/aspects and
condition must be weighed together), and chapter 16 (house topics):
https://www.wisdomlib.org/hinduism/book/phaladeepika-by-mantreswara-text-and-translation/d/doc1621587.html
https://www.wisdomlib.org/hinduism/book/phaladeepika-by-mantreswara-text-and-translation/d/doc1621588.html
Varāhamihira, Brihat Jataka, Iyer 1885 edition:
https://wellcomecollection.org/works/afmgm695
The output is a modern plain-language interpretation of selected traditional
relations. It neither reproduces classical text nor makes literal event promises.
No inherited narrative, house scores, probability or wellness/wealth prognosis.
"""
from ..engine import PL, PL_HI, SIGNS, SIGNS_HI

# EN, simple Hindi, Roman Hindi; not translations of a copyrighted report.
HOUSE = {
    1: ("identity and personal choices", "स्वभाव और निजी फैसले", "swabhav aur apne faisle"),
    2: ("family resources and accumulated money", "परिवार के संसाधन और बचत", "parivaar ke resources aur bachat"),
    3: ("communication, initiative and shorter journeys", "बातचीत, पहल और छोटी यात्राएँ", "baatcheet, pahal aur chhoti yatra"),
    4: ("home, ground-level learning and security", "घर, बुनियादी पढ़ाई और स्थिरता", "ghar, buniyadi padhai aur sthirta"),
    5: ("learning, creativity and caring for children", "सीखना, रचनात्मकता और बच्चों की देखभाल", "seekhna, creativity aur bachchon ki dekhbhaal"),
    6: ("routine, service and handling obligations", "दिनचर्या, सेवा और जिम्मेदारियाँ", "routine, service aur zimmedariyan"),
    7: ("close partnerships and dealing with others", "निकट साझेदारी और दूसरों से व्यवहार", "nazdeeki partnerships aur dusron se vyavahar"),
    8: ("shared resources and change", "साझे संसाधन और बदलाव", "shared resources aur badlav"),
    9: ("higher learning, mentors and longer journeys", "उच्च शिक्षा, मार्गदर्शक और लंबी यात्राएँ", "higher studies, mentors aur lambi yatra"),
    10: ("work and public responsibility", "काम और सार्वजनिक जिम्मेदारी", "kaam aur public responsibilities"),
    11: ("groups, goals and gains", "समूह, लक्ष्य और लाभ", "groups, goals aur gains"),
    12: ("expenses, distance and withdrawal", "खर्च, दूरी और एकांत", "kharch, doori aur ekaant"),
}
# Child-facing meanings deliberately exclude marriage, financial forecasts and career.
CHILD_HOUSE = {
    **HOUSE,
    2: ("family surroundings and familiar language", "पारिवारिक माहौल और परिचित भाषा", "ghar ka mahaul aur parichit bhasha"),
    5: ("play, learning and creativity", "खेल, सीखना और रचनात्मकता", "khel, seekhna aur creativity"),
    6: ("daily habits and age-appropriate responsibilities", "रोज की आदतें और उम्र के अनुसार काम", "roz ki aadatein aur umar ke anusaar kaam"),
    7: ("cooperation and sharing", "सहयोग और मिल-बाँटकर रहना", "sahyog aur mil-baantkar rehna"),
    8: ("changes in familiar surroundings", "परिचित माहौल में बदलाव", "parichit mahaul mein badlav"),
    10: ("structure and organized activities", "व्यवस्था और नियमित गतिविधियाँ", "structure aur organized activities"),
    11: ("friends and group activities", "दोस्त और समूह की गतिविधियाँ", "dost aur group activities"),
    12: ("rest and quiet time", "आराम और शांत समय", "aaraam aur shaant samay"),
}
ROMAN_SIGNS = ("Mesh","Vrishabh","Mithun","Kark","Singh","Kanya","Tula","Vrishchik","Dhanu","Makar","Kumbh","Meen")
ROMAN_PLANET = dict(zip(PL, ("Surya", "Chandra", "Mangal", "Budh", "Guru", "Shukra", "Shani", "Rahu", "Ketu")))
DIG = {
    "exalted": ("exalted", "उच्च राशि", "uchch rashi"),
    "moolatrikona": ("moolatrikona", "मूलत्रिकोण", "mooltrikon"),
    "own": ("own sign", "स्वराशि", "swa-rashi"),
    "debilitated": ("debilitated", "नीच राशि", "neech rashi"),
    "great friend": ("great-friend sign", "अति मित्र राशि", "ati-mitra rashi"),
    "friend": ("friend sign", "मित्र राशि", "mitra rashi"),
    "neutral": ("neutral sign", "सम राशि", "sam rashi"),
    "enemy": ("enemy sign", "शत्रु राशि", "shatru rashi"),
    "great enemy": ("great-enemy sign", "अति शत्रु राशि", "ati-shatru rashi"),
}
# Rule identifiers are stable and internal. Descriptions are factual, not scored.
STRONG = {"exalted", "own", "moolatrikona"}
CHALLENGE = {"debilitated", "enemy", "great enemy"}


def _languages(lang):
    return {"en": (0,), "hi": (1,), "hinglish": (2,), "hl": (2,), "bi": (0, 1)}.get(lang, (0,))


def _planet(p, i):
    return p if i == 0 else PL_HI.get(p, p) if i == 1 else ROMAN_PLANET.get(p, p)


def _sign(F,p,i):
    return (SIGNS,SIGNS_HI,ROMAN_SIGNS)[i][F.P[p]["sign"]]


def _line(i, en, hi, ro):
    return (en, hi, ro)[i]


def _house(h, i, child=False):
    return (CHILD_HOUSE if child else HOUSE)[h][i]


def _relation(F, a, b):
    """One exact whole-sign relationship between two house rulers; no node aspects."""
    p, q = F.lord(a), F.lord(b)
    if p == q:
        return "shared"
    if F.exch(p, q):
        return "exchange"
    if F.h_of(p) == b or F.h_of(q) == a:
        return "placement"
    if F.conj(p, q):
        return "conjunction"
    if F.mutual7(p, q):
        return "seventh"
    # Graha drishti is declared whole-sign, not a tight longitude conjunction.
    if p in F.aspected_by(F.h_of(q)) or q in F.aspected_by(F.h_of(p)):
        return "aspect"
    return None


RELATION = {
    "shared": ("same ruler", "एक ही स्वामी", "ek hi swami"),
    "placement": ("one ruler in the other house", "एक स्वामी दूसरे भाव में", "ek swami dusre bhaav mein"),
    "conjunction": ("rulers share a sign", "स्वामी एक राशि में", "swami ek rashi mein"),
    "exchange": ("rulers exchange signs", "स्वामियों की राशि का परिवर्तन", "swamiyon ka rashi parivartan"),
    "seventh": ("rulers opposite each other", "स्वामी एक-दूसरे के सामने", "swami ek-dusre ke saamne"),
    "aspect": ("rulers connected by planetary aspect", "स्वामी ग्रह-दृष्टि से जुड़े", "swami graha drishti se jude"),
}


# Each question is answered by a different set of explicitly named house links.
# No life-stage assumptions (married, employed, parents, income) are made.
TOPICS = [
    ("career", ("Work and livelihood", "काम और आजीविका", "Kaam aur aajeevika"),
     ("What does the chart connect with work, and can it distinguish employment from independent work?",
      "काम किस विषय से जुड़ता है और नौकरी या स्वतंत्र काम में क्या संकेत है?",
      "Kaam kis vishay se judta hai, aur job ya independent work mein kya sanket hai?"), 10, (6, 7, 9, 11),
     ("It cannot select a profession, predict a promotion, or determine which work arrangement will earn more.",
      "इससे निश्चित पेशा, पदोन्नति या किस काम में अधिक कमाई होगी, तय नहीं होती।",
      "Isse pakka profession, promotion ya kis kaam se zyada kamai hogi, tay nahi hota.")),
    ("education", ("Education and skills", "शिक्षा और कौशल", "Shiksha aur skills"),
     ("Where do learning, creativity and higher study connect in this chart?",
      "इस कुंडली में सीखने, रचनात्मकता और उच्च शिक्षा का क्या संबंध है?",
      "Is kundali mein learning, creativity aur higher studies ka kya sambandh hai?"), 5, (4, 9, 3),
     ("The chart does not measure intelligence, exam marks, academic ability or admission chances.",
      "कुंडली बुद्धि, परीक्षा के अंक, योग्यता या प्रवेश मिलने की संभावना नहीं मापती।",
      "Kundali intelligence, exam marks, ability ya admission ki chance nahi naapti.")),
    ("wealth", ("Money and commitments", "धन और जिम्मेदारियाँ", "Dhan aur zimmedariyan"),
     ("How are savings, gains and financial obligations related?",
      "बचत, लाभ और आर्थिक जिम्मेदारियाँ आपस में कैसे जुड़ती हैं?",
      "Bachat, gains aur financial zimmedariyan aapas mein kaise judti hain?"), 2, (11, 6, 8, 12),
     ("No income, debt, investment return, windfall or financial decision can be established by the chart.",
      "कुंडली से आय, कर्ज, निवेश का लाभ, अचानक धन या आर्थिक फैसला निश्चित नहीं होता।",
      "Kundali se income, debt, investment return, achanak dhan ya financial faisla tay nahi hota.")),
    ("marriage", ("Close relationships", "निकट संबंध", "Nazdeeki sambandh"),
     ("What relationship themes are linked, including cooperation and possible friction?",
      "निकट संबंधों में सहयोग और मतभेद से जुड़े कौन-से विषय दिखते हैं?",
      "Nazdeeki sambandhon mein cooperation aur matbhed se jude kaun-se vishay dikhte hain?"), 7, (2, 11, 6, 8),
     ("This cannot establish whether, when or whom someone will marry; it cannot describe a partner's actual conduct or predict separation.",
      "इससे विवाह होगा या नहीं, कब या किससे होगा, तय नहीं होता। साथी का असली व्यवहार या अलगाव भी नहीं बताया जा सकता।",
      "Isse shaadi hogi ya nahi, kab ya kisse hogi tay nahi hota. Partner ka asli behaviour ya separation bhi nahi bataya ja sakta.")),
    ("family", ("Family and care", "परिवार और देखभाल", "Parivaar aur dekhbhaal"),
     ("What connects family life, home and caring responsibilities?",
      "परिवार, घर और देखभाल की जिम्मेदारियाँ कैसे जुड़ती हैं?",
      "Parivaar, ghar aur care ki zimmedariyan kaise judti hain?"), 4, (2, 5, 3, 9),
     ("These are themes of family relationships and care, not evidence of pregnancy, fertility, number of children or another person's life events.",
      "ये परिवार और देखभाल के विषय हैं, गर्भधारण, प्रजनन क्षमता, बच्चों की संख्या या किसी दूसरे के जीवन की घटना का प्रमाण नहीं।",
      "Ye parivaar aur care ke themes hain, pregnancy, fertility, bachchon ki sankhya ya kisi aur ki life event ka proof nahi.")),
    ("home", ("Home and property", "घर और संपत्ति", "Ghar aur sampatti"),
     ("What ties home and stability to resources, work or distance?",
      "घर और स्थिरता का संसाधन, काम या दूरी से क्या संबंध है?",
      "Ghar aur sthirta ka resources, kaam ya doori se kya sambandh hai?"), 4, (2, 10, 11, 12),
     ("Property ownership, a purchase date, house quality, legal title and the ability to repay a loan are not determined by a chart.",
      "घर खरीदना, तारीख, मकान की गुणवत्ता, कानूनी मालिकाना हक या ऋण चुकाने की क्षमता कुंडली से तय नहीं होती।",
      "Property ownership, kharid ki date, ghar ki quality, legal title ya loan chukane ki capacity kundali se tay nahi hoti.")),
    ("travel", ("Travel and living away", "यात्रा और दूर रहना", "Yatra aur door rehna"),
     ("Do the traditional travel houses connect with study, work or changing residence?",
      "यात्रा से जुड़े भाव पढ़ाई, काम या निवास बदलने से जुड़ते हैं?",
      "Yatra se jude bhaav padhai, kaam ya rehne ki jagah badalne se judte hain?"), 9, (3, 12, 4, 10),
     ("The chart cannot show an actual visa approval, country, trip, relocation or settlement date.",
      "वीजा मिलना, देश, वास्तविक यात्रा, स्थान बदलना या बसने की तारीख तय नहीं होती।",
      "Visa approval, desh, actual trip, relocation ya basne ki date tay nahi hoti.")),
    ("wellbeing", ("Daily life and wellbeing", "दिनचर्या और रोजमर्रा का जीवन", "Routine aur wellbeing"),
     ("Which chart themes connect personal choices with routine and rest?",
      "निजी फैसलों का दिनचर्या और आराम से क्या संबंध है?",
      "Apne faislon ka routine aur rest se kya sambandh hai?"), 1, (6, 4, 12),
     ("This is not a physical or mental-health assessment; the chart cannot diagnose, predict illness, injury, lifespan or recovery.",
      "यह शारीरिक या मानसिक स्वास्थ्य की जाँच नहीं है। बीमारी, चोट, आयु या ठीक होने का समय कुंडली नहीं बताती।",
      "Ye physical ya mental health assessment nahi hai; kundali diagnosis, illness, injury, lifespan ya recovery predict nahi karti.")),
]

CHILD_TOPICS = [
    ("learning", ("Learning and play", "सीखना और खेल", "Seekhna aur khel"),
     ("What are the traditional connections between learning, play and creative exploration?",
      "सीखने, खेल और रचनात्मक खोज के क्या पारंपरिक संबंध हैं?",
      "Seekhne, khel aur creative exploration ke kya paramparik sambandh hain?"), 5, (4, 3, 9),
     ("A birth chart cannot establish a child's intelligence, abilities, school results or eventual occupation.",
      "जन्म कुंडली बच्चे की बुद्धि, योग्यता, परीक्षा के परिणाम या भविष्य का पेशा तय नहीं करती।",
      "Janm kundali bachche ki intelligence, ability, exam result ya future occupation tay nahi karti.")),
    ("home", ("Home and familiar routines", "घर और परिचित दिनचर्या", "Ghar aur parichit routine"),
     ("What connects the home environment and familiar habits?",
      "घर के माहौल और परिचित आदतों का क्या संबंध है?",
      "Ghar ke mahaul aur parichit aadaton ka kya sambandh hai?"), 4, (2, 5, 6),
     ("A chart does not establish home circumstances, a parent's behaviour or future family events.",
      "कुंडली घर की वास्तविक स्थिति, अभिभावक का व्यवहार या भविष्य की पारिवारिक घटना तय नहीं करती।",
      "Kundali ghar ki asli situation, parent ka behaviour ya future family events tay nahi karti.")),
    ("communication", ("Communication and cooperation", "बातचीत और सहयोग", "Baatcheet aur sahyog"),
     ("How do the communication, play and group themes connect?",
      "बातचीत, खेल और समूह से जुड़े विषय कैसे मिलते हैं?",
      "Baatcheet, khel aur group themes kaise milte hain?"), 3, (2, 5, 7, 11),
     ("The chart cannot determine language milestones, social ability or a child's actual behaviour.",
      "कुंडली बोलना सीखने की उम्र, सामाजिक योग्यता या बच्चे का असली व्यवहार नहीं बताती।",
      "Kundali language milestones, social ability ya bachche ka actual behaviour nahi batati.")),
    ("routine", ("Daily rhythms", "रोज की लय", "Roz ki lay"),
     ("Which traditional themes connect self, daily habits and quiet time?",
      "स्वभाव, रोज की आदतें और शांत समय के कौन-से पारंपरिक संबंध हैं?",
      "Swabhav, roz ki aadatein aur shaant samay ke kaun-se paramparik sambandh hain?"), 1, (6, 4, 12),
     ("This cannot determine the child's development, health, temperament, illness, sleep needs or safety.",
      "इससे बच्चे का विकास, स्वास्थ्य, स्वभाव, बीमारी, नींद की जरूरत या सुरक्षा तय नहीं होती।",
      "Isse bachche ka development, health, temperament, illness, sleep needs ya safety tay nahi hoti.")),
]


def _anchor(F, primary, i):
    ruler = F.lord(primary)
    h = F.h_of(ruler)
    p = _planet(ruler, i)
    return _line(i, f"House {primary} is ruled by {p}, placed in house {h}.",
                 f"भाव {primary} के स्वामी {p}, भाव {h} में हैं।",
                 f"Bhaav {primary} ke swami {p}, bhaav {h} mein hain.")


def _fact_condition(F, primary, i):
    p = F.lord(primary)
    data = F.P[p]
    dig = data.get("dig")
    d = DIG.get(dig)
    conditions = []
    if d:
        conditions.append(d[i])
    # No claim made for nodes; house rulers always the seven classical planets.
    if data.get("combust"):
        conditions.append(_line(i, "combust (near the Sun)", "अस्त (सूर्य के निकट)", "ast (Surya ke nazdeek)"))
    if data.get("retro"):
        conditions.append(_line(i, "retrograde", "वक्री", "vakri"))
    if not conditions:
        return None
    name, sign = _planet(p, i), _sign(F,p,i)
    return _line(i, f"{name} in {sign}: {', '.join(conditions)}.",
                 f"{name} की राशि {sign}: {', '.join(conditions)}।",
                 f"{name} ki rashi {sign}: {', '.join(conditions)}.")


def _influences(F, primary, i):
    occ = [_planet(p, i) for p in F.occ(primary)]
    asp = [_planet(p, i) for p in F.aspected_by(primary)]
    none = _line(i, "none", "कोई नहीं", "koi nahi")
    return _line(i, f"House {primary}: occupants {', '.join(occ) or none}; classical aspects from {', '.join(asp) or none}.",
                 f"भाव {primary}: ग्रह {', '.join(occ) or none}; पारंपरिक ग्रह-दृष्टि {', '.join(asp) or none} से।",
                 f"Bhaav {primary}: graha {', '.join(occ) or none}; paramparik graha drishti {', '.join(asp) or none} se.")


def _connection(F, a, b, r, i):
    p, q = _planet(F.lord(a), i), _planet(F.lord(b), i)
    why = RELATION[r][i]
    x, y = F.h_of(F.lord(a)), F.h_of(F.lord(b))
    return _line(i, f"House {a} ({p} in {x}) and house {b} ({q} in {y}): {why}.",
                 f"भाव {a} ({p}, भाव {x} में) और भाव {b} ({q}, भाव {y} में): {why}।",
                 f"Bhaav {a} ({p}, bhaav {x} mein) aur bhaav {b} ({q}, bhaav {y} mein): {why}.")


def _qualification(F, primary, i, child):
    p = F.lord(primary)
    d = F.P[p]
    h = F.h_of(p)
    parts = []
    # Distinguish condition from automatic benefit/harm (including mixed signals).
    name, sign = _planet(p,i), _sign(F,p,i)
    dignity = DIG.get(d.get("dig"))
    if d.get("dig") in STRONG:
        parts.append(_line(i, f"{name} is in {sign} ({dignity[i]}): a reinforcing factor under the traditional dignity rules.",
                           f"{name} की राशि {sign} ({dignity[i]}) है; पारंपरिक नियम इसे बल देने वाला संकेत मानते हैं।",
                           f"{name} ki rashi {sign} ({dignity[i]}) hai; paramparik niyamon mein ye bal dene wala sanket hai."))
    if p in F.aspected_by(primary):
        parts.append(_line(i, "The ruler also aspects its own house, a separate reinforcing factor.",
                           "स्वामी की अपने भाव पर दृष्टि भी है, यह अलग बल देने वाला संकेत है।",
                           "Swami ki apne bhaav par drishti bhi hai, ye alag supporting factor hai."))
    if d.get("dig") in CHALLENGE:
        parts.append(_line(i, f"{name} is in {sign} ({dignity[i]}), a qualification to weigh rather than a verdict of failure.",
                           f"{name} की राशि {sign} ({dignity[i]}) है; इस संकेत को साथ में देखें, इसे असफलता न समझें।",
                           f"{name} ki rashi {sign} ({dignity[i]}) hai; is sanket ko saath mein dekhein, ise asafalta na samjhein."))
    if d.get("combust"):
        parts.append(_line(i, "Combustion is an additional qualification in the selected tradition.",
                           "अस्त होना चुनी गई परंपरा में एक और सीमित करने वाला संकेत है।",
                           "Ast hona chuni gayi parampara mein ek aur qualification hai."))
    if h in (6, 8, 12):
        parts.append(_line(i, f"House {h} adds a second context ({_house(h, i, child)}) rather than automatic harm.",
                           f"भाव {h} का अतिरिक्त विषय है: {_house(h, i, child)}। इसे अपने-आप हानि न समझें।",
                           f"Bhaav {h} ka doosra sandarbh hai: {_house(h, i, child)}. Ise apne-aap haani na samjhein."))
    # Jupiter and Venus influence does not mean guaranteed good; Saturn/Mars do not
    # universally mean harm, particularly when they own the very house concerned.
    occ_asp = set(F.occ(primary)) | set(F.aspected_by(primary))
    if occ_asp & {"Saturn", "Mars"} and occ_asp & {"Jupiter", "Venus"}:
        parts.append(_line(i, "Both the Saturn/Mars and Jupiter/Venus groups influence this house. The traditional reading is not one-sided.",
                           "इस भाव पर शनि/मंगल और गुरु/शुक्र दोनों समूहों का प्रभाव है। पारंपरिक व्याख्या एकतरफा नहीं है।",
                           "Is bhaav par Shani/Mangal aur Guru/Shukra dono groups ka asar hai; reading ektarfa nahi hai."))
    return " ".join(parts)


def _career_choice(F, links, i):
    service, partnership = 6 in links, 7 in links
    if service and partnership:
        return _line(i, "Both the service and partnership houses connect with work; the chart does not prefer one arrangement over the other.",
                     "सेवा और साझेदारी दोनों भाव काम से जुड़े हैं; कुंडली किसी एक व्यवस्था को बेहतर नहीं बताती।",
                     "Service aur partnership dono bhaav kaam se jude hain; kundali kisi ek ko behtar nahi batati.")
    if service:
        return _line(i, "The service-house connection is more explicit under these selected rules than the partnership connection. It is not a job-only verdict.",
                     "इन चुने हुए नियमों में सेवा भाव का संबंध साझेदारी से अधिक स्पष्ट है। यह केवल नौकरी करने का निर्णय नहीं है।",
                     "In selected rules mein service bhaav ka sambandh partnership se zyada clear hai; ye job-only faisla nahi.")
    if partnership:
        return _line(i, "The partnership-house connection is more explicit under these selected rules than the service connection. It is not proof of business success.",
                     "इन चुने हुए नियमों में साझेदारी भाव का संबंध सेवा से अधिक स्पष्ट है। यह व्यवसाय की सफलता का प्रमाण नहीं है।",
                     "In selected rules mein partnership bhaav ka sambandh service se zyada clear hai; ye business success ka proof nahi.")
    return _line(i, "Neither service nor partnership has a direct ruler connection under these rules; no job-versus-business preference is inferred.",
                 "इन नियमों में सेवा या साझेदारी का सीधा स्वामी-संबंध नहीं है; नौकरी और व्यवसाय में कोई झुकाव नहीं कहा गया।",
                 "In rules mein service ya partnership ka seedha swami-sambandh nahi; job aur business mein koi preference nahi nikali gayi.")


# Interpret a real ruler connection within the specific question, instead of using
# one generic paragraph for unrelated life areas. These are domain interpretations,
# not verbatim passages or a claim that the connection proves a life outcome.
LINK_READ = {
    "career": {
        9: ("Higher study or mentorship is tied to work.", "उच्च शिक्षा या मार्गदर्शन का काम से संबंध है।", "Higher studies ya mentorship ka kaam se sambandh hai."),
        11: ("Work and group or client networks are connected.", "काम का समूह या संपर्कों से संबंध है।", "Kaam ka groups ya contacts se sambandh hai."),
    },
    "education": {
        4: ("Learning and the home or foundational education are connected.", "सीखने का घर या बुनियादी शिक्षा से संबंध है।", "Learning ka ghar ya buniyadi shiksha se sambandh hai."),
        9: ("Creative learning and advanced education are linked.", "रचनात्मक सीखने और उच्च शिक्षा का संबंध है।", "Creative learning aur higher education ka sambandh hai."),
        3: ("Practice, communication and initiative are linked with learning.", "अभ्यास, बातचीत और पहल का सीखने से संबंध है।", "Practice, baatcheet aur pahal ka learning se sambandh hai."),
    },
    "wealth": {
        11: ("Accumulating resources and the gains house are connected.", "संसाधन जमा करने और लाभ भाव का संबंध है।", "Resources jama karne aur gains bhaav ka sambandh hai."),
        6: ("Savings and obligations are linked; the chart does not say a debt exists.", "बचत और जिम्मेदारियों का संबंध है; इससे कर्ज होना तय नहीं होता।", "Bachat aur obligations ka sambandh hai; isse debt hona tay nahi hota."),
        8: ("Personal resources and shared commitments are linked.", "निजी संसाधनों और साझा जिम्मेदारियों का संबंध है।", "Personal resources aur shared commitments ka sambandh hai."),
        12: ("The savings and expense houses are connected, so the interpretation must include outflow as well as accumulation.", "बचत और खर्च भाव जुड़े हैं; जमा के साथ खर्च को भी पढ़ना होगा।", "Bachat aur kharch bhaav jude hain; jama ke saath outflow ko bhi padhna hoga."),
    },
    "marriage": {
        2: ("Family surroundings and close partnership are connected.", "परिवार के माहौल और निकट साझेदारी का संबंध है।", "Parivaar ke mahaul aur close partnership ka sambandh hai."),
        11: ("Partnership is connected with shared goals or social circles.", "साझेदारी का साझा लक्ष्यों या सामाजिक संपर्कों से संबंध है।", "Partnership ka shared goals ya social circles se sambandh hai."),
        6: ("Daily obligations enter the partnership reading; this is not evidence of conflict.", "साझेदारी की व्याख्या में रोज की जिम्मेदारियाँ जुड़ती हैं; यह झगड़े का प्रमाण नहीं है।", "Partnership reading mein daily responsibilities aati hain; ye conflict ka evidence nahi."),
        8: ("Shared commitments and adjustment to change enter the partnership reading.", "साझा जिम्मेदारियाँ और बदलाव के साथ तालमेल साझेदारी से जुड़ते हैं।", "Shared commitments aur badlav se adjustment partnership reading mein judte hain."),
    },
    "family": {
        2: ("Home and extended family resources or customs are connected.", "घर और परिवार के संसाधनों या रीति-रिवाजों का संबंध है।", "Ghar aur family resources ya customs ka sambandh hai."),
        5: ("Home and caring or teaching roles are connected.", "घर और देखभाल या सिखाने की भूमिकाओं का संबंध है।", "Ghar aur care ya teaching roles ka sambandh hai."),
        3: ("Communication and initiative enter the family reading.", "बातचीत और पहल परिवार से जुड़े विषय हैं।", "Baatcheet aur pahal family reading mein judte hain."),
        9: ("Family life and guidance from elders or mentors are connected.", "पारिवारिक जीवन और बड़ों या मार्गदर्शकों से सीखने का संबंध है।", "Family life aur elders ya mentors se guidance ka sambandh hai."),
    },
    "home": {
        2: ("Home and accumulated resources are connected.", "घर और जमा संसाधनों का संबंध है।", "Ghar aur accumulated resources ka sambandh hai."),
        10: ("Work and home are linked; a connection is not proof of a move.", "काम और घर जुड़े हैं; यह स्थान बदलने का प्रमाण नहीं है।", "Kaam aur ghar jude hain; ye relocation ka proof nahi."),
        11: ("Home and the gains or goals house are connected.", "घर और लाभ या लक्ष्य भाव का संबंध है।", "Ghar aur gains ya goals bhaav ka sambandh hai."),
        12: ("The home and distance or expense houses are connected.", "घर और दूरी या खर्च भाव जुड़े हैं।", "Ghar aur doori ya expense bhaav jude hain."),
    },
    "travel": {
        3: ("Both shorter and longer journey houses are linked.", "छोटी और लंबी यात्रा के भाव जुड़े हैं।", "Chhoti aur lambi yatra ke bhaav jude hain."),
        12: ("Longer journeys and living away are linked as traditional themes.", "लंबी यात्रा और दूर रहने के पारंपरिक विषय जुड़े हैं।", "Lambi yatra aur door rehne ke paramparik themes jude hain."),
        4: ("Travel themes connect with the home or place of residence.", "यात्रा के विषय घर या निवास से जुड़े हैं।", "Yatra ke themes ghar ya residence se jude hain."),
        10: ("Work and longer journeys are connected.", "काम और लंबी यात्राओं का संबंध है।", "Kaam aur lambi yatra ka sambandh hai."),
    },
    "wellbeing": {
        6: ("Daily obligations and personal choices are connected.", "रोज की जिम्मेदारियों और निजी फैसलों का संबंध है।", "Daily obligations aur apne faislon ka sambandh hai."),
        4: ("Home, familiar surroundings and personal choices are connected.", "घर, परिचित माहौल और निजी फैसलों का संबंध है।", "Ghar, parichit mahaul aur apne faislon ka sambandh hai."),
        12: ("Quiet or private time is connected with the self house.", "एकांत या शांत समय का स्वभाव भाव से संबंध है।", "Ekaant ya shaant samay ka self bhaav se sambandh hai."),
    },
}
CHILD_LINK_READ = {
    "learning": LINK_READ["education"],
    "home": {
        2: ("The familiar language and family setting enter the home reading.", "परिचित भाषा और पारिवारिक माहौल घर की व्याख्या में आते हैं।", "Parichit bhasha aur family setting ghar ki reading mein aate hain."),
        5: ("Home and play or creative exploration are connected.", "घर और खेल या रचनात्मक खोज का संबंध है।", "Ghar aur khel ya creative exploration ka sambandh hai."),
        6: ("Home and daily habits are connected.", "घर और रोज की आदतों का संबंध है।", "Ghar aur roz ki aadaton ka sambandh hai."),
    },
    "communication": {
        2: ("Communication and familiar language are connected.", "बातचीत और परिचित भाषा का संबंध है।", "Baatcheet aur parichit bhasha ka sambandh hai."),
        5: ("Play and creative expression enter the communication reading.", "खेल और रचनात्मक अभिव्यक्ति बातचीत से जुड़े हैं।", "Khel aur creative expression communication se jude hain."),
        7: ("Sharing and cooperation are connected with communication.", "मिल-बाँटकर रहना और सहयोग बातचीत से जुड़े हैं।", "Mil-baantkar rehna aur cooperation baatcheet se jude hain."),
        11: ("Friends and group activities are connected with communication.", "दोस्त और समूह की गतिविधियाँ बातचीत से जुड़ी हैं।", "Dost aur group activities baatcheet se jude hain."),
    },
    "routine": LINK_READ["wellbeing"],
}


def _summary(F, topic, i, child):
    key,title,_,primary,_,_=topic
    ruler=F.lord(primary)
    h=F.h_of(ruler)
    name, sign=_planet(ruler,i),_sign(F,ruler,i)
    target=_house(h,i,child)
    labels={
        "career":("Work's chart context","काम का कुंडली-संदर्भ","Kaam ka kundali-sandarbh"),
        "education":("Learning's chart context","सीखने का कुंडली-संदर्भ","Learning ka kundali-sandarbh"),
        "wealth":("Savings' chart context","बचत का कुंडली-संदर्भ","Bachat ka kundali-sandarbh"),
        "marriage":("Partnership's chart context","साझेदारी का कुंडली-संदर्भ","Partnership ka kundali-sandarbh"),
        "family":("Home and care roles","घर और देखभाल का संदर्भ","Ghar aur care roles"),
        "home":("Home and stability","घर और स्थिरता का संदर्भ","Ghar aur sthirta"),
        "travel":("Longer journeys' chart context","लंबी यात्राओं का संदर्भ","Lambi yatra ka sandarbh"),
        "wellbeing":("Self and daily rhythm","स्वभाव और दिनचर्या का संदर्भ","Swabhav aur daily rhythm"),
        "learning":("Learning and play","सीखने और खेल का संदर्भ","Seekhne aur khel ka sandarbh"),
        "communication":("Communication and initiative","बातचीत और पहल का संदर्भ","Baatcheet aur pahal ka sandarbh"),
        "routine":("Self and daily rhythm","स्वभाव और दिनचर्या का संदर्भ","Swabhav aur daily rhythm"),
    }
    label=labels[key][i]
    return _line(i,f"{label}: {target} ({name} in {sign}, house {h}).",
                 f"{label}: {target} ({name}, {sign} राशि, भाव {h})।",
                 f"{label}: {target} ({name}, {sign} rashi, bhaav {h}).")


def _reading(F, topic, links, i, child):
    key, _, _, primary, _, _ = topic
    # The concise summary states the anchor placement. Here the additional
    # charter links answer the question directly rather than repeat it.
    out = []
    if key == "career":
        out.append(_career_choice(F, links, i))
        others = [n for n in links if n not in (6, 7)]
    else:
        others = list(links)
    texts = (CHILD_LINK_READ if child else LINK_READ)[key]
    if others:
        out.extend(texts[n][i] for n in others)
    elif key != "career":
        out.append(_line(i, "No direct ruler link was found to the other houses checked for this question.",
                         "इस प्रश्न के बाकी जाँचे गए भावों से सीधा स्वामी-संबंध नहीं मिला।",
                         "Is sawaal ke baaki checked bhaavon se seedha swami-sambandh nahi mila."))
    q = _qualification(F, primary, i, child)
    if q:
        out.append(q)
    return " ".join(out)


def topic_readings(F, lang):
    """Return plain-text topic Q&A, using only calculated data and explicit rules.

    Renderer must escape strings. English/Hindi paired line-by-line for 'bi'.
    The input Facts age flag chooses child-safe vocabulary and scope.
    """
    child = bool(F.child)
    idx = _languages(lang)
    def combine(make):
        return "\n".join(make(i) for i in idx)
    output = []
    for topic in CHILD_TOPICS if child else TOPICS:
        _, title, question, primary, other, limit = topic
        links = {h: kind for h in other if (kind := _relation(F, primary, h))}
        evidence = [combine(lambda i: _anchor(F, primary, i))]
        if _fact_condition(F, primary, 0):
            evidence.append(combine(lambda i: _fact_condition(F, primary, i)))
        evidence.append(combine(lambda i: _influences(F, primary, i)))
        for h, kind in links.items():
            evidence.append(combine(lambda i, h=h, kind=kind: _connection(F, primary, h, kind, i)))
        output.append(dict(title=combine(lambda i: title[i]), question=combine(lambda i: question[i]),
                           reading=combine(lambda i: _reading(F, topic, links, i, child)),
                           summary=combine(lambda i: _summary(F, topic, i, child)),
                           evidence=evidence, limitations=combine(lambda i: limit[i])))
    return output
