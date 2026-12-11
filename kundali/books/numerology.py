"""Indian (Chaldean-letter) numerology from the birth date and the name, and how it agrees with the kundali.

Plain facts only: every number below is a fixed calculation, so the same input always gives the same result.
Text is honest: each number has a real weakness as well as a strength."""
from ..log import skipped as _skipped
import datetime as dt
from ..engine import NF

CHALDEAN = dict(A=1, B=2, C=3, D=4, E=5, F=8, G=3, H=5, I=1, J=1, K=2, L=3, M=4, N=5, O=7, P=8, Q=1, R=2, S=3, T=4,
                U=6, V=6, W=6, X=5, Y=1, Z=7)
PLANET = {1: 'Sun', 2: 'Moon', 3: 'Jupiter', 4: 'Rahu', 5: 'Mercury', 6: 'Venus', 7: 'Ketu', 8: 'Saturn', 9: 'Mars'}
_AS = {'Rahu': 'Saturn', 'Ketu': 'Mars'}          # shadow planets behave like these for friendship


def root(n):
    n = abs(int(n))
    while n > 9: n = sum(int(d) for d in str(n))
    return n or 9


def mulank(d): return root(d.day)
def bhagyank(d): return root(sum(int(x) for x in f'{d.day:02d}{d.month:02d}{d.year}'))
def name_total(name): return sum(CHALDEAN.get(ch, 0) for ch in (name or '').upper())
def name_number(name): return root(name_total(name)) if name_total(name) else None
def personal_year(d, year): return root(root(d.day) + root(d.month) + root(year))


def relation(a, b):
    """'friend' | 'enemy' | 'neutral' between the planets of two numbers (natural friendship)."""
    if a == b: return 'friend'
    pa, pb = _AS.get(PLANET[a], PLANET[a]), _AS.get(PLANET[b], PLANET[b])
    if pa == pb: return 'friend'
    fa, ea = NF[pa][0], NF[pa][1]
    fb, eb = NF[pb][0], NF[pb][1]
    if pb in fa and pa in fb: return 'friend'
    if pb in ea or pa in eb: return 'enemy'
    if pb in fa or pa in fb: return 'friend'
    return 'neutral'


# ---- number portraits: (hi, en) for nature, strength, weakness, work, money, health
NUM = {
    1: dict(
        nature=('नेतृत्व करने वाला, स्वतंत्र, अपने निर्णय खुद लेने वाला स्वभाव।', 'A leader by nature: independent, wants to decide for yourself.'),
        good=('पहल करना, जिम्मेदारी लेना, अधिकारियों और बड़े लोगों से काम निकलवाना।', 'Taking the first step, carrying responsibility, getting work done with people in authority.'),
        bad=('अहं और जिद। दूसरों की सलाह न सुनना रिश्ते और साझेदारी बिगाड़ता है। अकेलापन भी आता है।', 'Ego and stubbornness. Not listening to advice damages relationships and partnerships, and can leave you lonely.'),
        work=('सरकार, प्रशासन, प्रबंधन, अपना व्यवसाय, राजनीति, चिकित्सा।', 'Government, administration, management, own business, politics, medicine.'),
        money=('कमाई अच्छी, पर दिखावे और प्रतिष्ठा पर खर्च अधिक।', 'Earns well, but spends a lot on image and status.'),
        health=('हृदय, आँखें, रक्तचाप, हड्डियाँ।', 'Heart, eyes, blood pressure, bones.')),
    2: dict(
        nature=('भावुक, कल्पनाशील, लोगों से जुड़ने वाला, बहुत संवेदनशील।', 'Emotional, imaginative, connects with people, very sensitive.'),
        good=('सहयोग, समझौता कराना, कला, देखभाल, लोगों की भावना समझना।', 'Cooperation, making peace, art, caring for others, reading feelings.'),
        bad=('मन जल्दी बदलता है; निर्णय टालना, असुरक्षा, मूड के उतार-चढ़ाव, दूसरों पर निर्भरता।', 'The mind changes quickly: putting off decisions, insecurity, mood swings, leaning on others.'),
        work=('सेवा, शिक्षा, नर्सिंग, होटल, खाद्य, जल-संबंधी काम, लेखन, कला।', 'Service, teaching, nursing, hotels, food, water-related work, writing, art.'),
        money=('आय में उतार-चढ़ाव; भावना में आकर खर्च।', 'Income goes up and down; spends on emotion.'),
        health=('मन की चिंता, नींद, पेट, कफ, जल-धारण।', 'Worry, sleep, stomach, cold and phlegm, water retention.')),
    3: dict(
        nature=('ज्ञानी, सिद्धांतवादी, सलाह देने वाला, अनुशासन पसंद।', 'Learned, principled, an adviser, likes discipline.'),
        good=('पढ़ाना, मार्गदर्शन, ईमानदारी, लोगों का भरोसा जीतना।', 'Teaching, guiding, honesty, winning people’s trust.'),
        bad=('उपदेश देने की आदत, खुद को सही मानना, ज़रूरत से ज़्यादा उदारता से नुकसान।', 'A habit of preaching, believing you are always right, losing money by being too generous.'),
        work=('शिक्षा, कानून, धर्म, वित्त, परामर्श, बैंकिंग, प्रबंधन।', 'Education, law, religion, finance, counselling, banking, management.'),
        money=('धन टिकता है, पर दूसरों की मदद में अधिक जाता है।', 'Money stays, but a lot goes in helping others.'),
        health=('यकृत, मोटापा, शुगर, चर्बी।', 'Liver, weight gain, blood sugar, fat.')),
    4: dict(
        nature=('अलग सोचने वाला, नियम तोड़ने वाला, मेहनती, विद्रोही स्वभाव।', 'Thinks differently, breaks rules, hard-working, rebellious.'),
        good=('नई तकनीक, खोज, कठिन काम में टिके रहना, व्यवस्था बनाना।', 'New technology, research, sticking with hard work, building systems.'),
        bad=('अचानक उलटफेर, गलतफहमी, विवाद, विरोधी। मित्र कम टिकते हैं; धन अचानक जाता है।', 'Sudden reversals, misunderstandings, disputes, opponents. Few lasting friends; money can go suddenly.'),
        work=('तकनीक, इंजीनियरिंग, आईटी, विदेश-संबंधी काम, शोध, बिजली।', 'Technology, engineering, IT, foreign-linked work, research, electricity.'),
        money=('कमाई के रास्ते अनोखे; बचत में अनुशासन ज़रूरी।', 'Unusual ways of earning; saving needs strict discipline.'),
        health=('नसें, अचानक रोग, एलर्जी, बेचैनी।', 'Nerves, sudden illness, allergies, restlessness.')),
    5: dict(
        nature=('तेज़ दिमाग, बोलने में कुशल, व्यापारी बुद्धि, बदलाव पसंद।', 'Quick mind, good talker, trader’s brain, likes change.'),
        good=('बातचीत, व्यापार, गणित, लेखन, नए लोगों से जल्दी जुड़ना।', 'Communication, trade, numbers, writing, connecting quickly with new people.'),
        bad=('बेचैनी, एक काम में न टिकना, जल्दबाज़ी में जोखिम, जुआ-सट्टे की ओर झुकाव।', 'Restlessness, not staying with one thing, hasty risks, a pull towards gambling and speculation.'),
        work=('व्यापार, मार्केटिंग, मीडिया, लेखा, यात्रा, संचार, बिक्री।', 'Business, marketing, media, accounts, travel, communication, sales.'),
        money=('जल्दी कमाता है, जल्दी गँवाता भी है।', 'Earns fast and can lose fast.'),
        health=('नसें, त्वचा, साँस, अनिद्रा।', 'Nerves, skin, breathing, sleeplessness.')),
    6: dict(
        nature=('सुंदरता, आराम और परिवार से प्रेम; आकर्षक और मिलनसार।', 'Loves beauty, comfort and family; attractive and sociable.'),
        good=('कला, डिज़ाइन, लोगों को खुश रखना, घर और रिश्ते संभालना।', 'Art, design, keeping people happy, running a home and relationships.'),
        bad=('भोग-विलास और दिखावे पर खर्च, आलस्य, रिश्तों में ज़रूरत से ज़्यादा उलझना।', 'Spending on luxury and show, laziness, getting too tangled in relationships.'),
        work=('फ़ैशन, कला, मनोरंजन, सौंदर्य, होटल, वाहन, वित्त।', 'Fashion, art, entertainment, beauty, hotels, vehicles, finance.'),
        money=('धन आता है, विलासिता में जाता है।', 'Money comes, and goes on luxury.'),
        health=('शुगर, गुर्दे, गला, हार्मोन।', 'Blood sugar, kidneys, throat, hormones.')),
    7: dict(
        nature=('गहरा सोचने वाला, आध्यात्मिक, अकेले रहना पसंद, अंतर्ज्ञानी।', 'A deep thinker, spiritual, likes being alone, intuitive.'),
        good=('शोध, विश्लेषण, आध्यात्म, किसी विषय की जड़ तक जाना।', 'Research, analysis, spirituality, getting to the root of a subject.'),
        bad=('लोगों से दूरी, शंका, निराशा, व्यावहारिक कामों से भागना; विवाह में दूरी।', 'Distance from people, suspicion, disappointment, avoiding practical work; distance in marriage.'),
        work=('शोध, चिकित्सा, ज्योतिष, दर्शन, विदेश, समुद्र-संबंधी काम।', 'Research, medicine, astrology, philosophy, foreign work, sea-related work.'),
        money=('धन के प्रति उदासीनता; अनियमित आय।', 'Indifferent to money; irregular income.'),
        health=('पेट, त्वचा, अज्ञात कारण वाले रोग, मानसिक थकान।', 'Stomach, skin, illness with unclear cause, mental tiredness.')),
    8: dict(
        nature=('गंभीर, धैर्यवान, मेहनती; सफलता देर से पर पक्की।', 'Serious, patient, hard-working; success comes late but lasts.'),
        good=('लंबी मेहनत, अनुशासन, बड़े संगठन चलाना, कठिन समय में टिके रहना।', 'Long effort, discipline, running large organisations, holding on in hard times.'),
        bad=('देरी, रुकावट, अकेलापन, निराशा। जीवन के पहले हिस्से में संघर्ष अधिक; लोग गलत समझते हैं।', 'Delay, obstacles, loneliness, low mood. More struggle in the first half of life; people misjudge you.'),
        work=('उद्योग, निर्माण, खनन, कानून, सरकार, ज़मीन, तेल, लोहा।', 'Industry, construction, mining, law, government, land, oil, iron.'),
        money=('धन धीरे-धीरे जुड़ता है; जल्दी अमीर बनने की कोशिश नुकसान देती है।', 'Money builds slowly; trying to get rich quickly causes loss.'),
        health=('जोड़, हड्डियाँ, दाँत, लंबे चलने वाले रोग, वात।', 'Joints, bones, teeth, long-running illness, stiffness.')),
    9: dict(
        nature=('साहसी, जोशीला, लड़ने को तैयार, रक्षक स्वभाव।', 'Brave, energetic, ready to fight, protective.'),
        good=('साहस, नेतृत्व, खेल, संकट में आगे आना, तेज़ काम।', 'Courage, leadership, sport, stepping up in a crisis, fast work.'),
        bad=('गुस्सा, जल्दबाज़ी, झगड़े, चोट और दुर्घटना का जोखिम, अधीरता।', 'Anger, haste, quarrels, risk of injury and accident, impatience.'),
        work=('सेना, पुलिस, खेल, इंजीनियरिंग, शल्य-चिकित्सा, ज़मीन, अग्नि-संबंधी काम।', 'Army, police, sport, engineering, surgery, land, fire-related work.'),
        money=('कमाई साहस से; जोखिम और कर्ज़ से सावधान।', 'Earns through boldness; careful with risk and debt.'),
        health=('रक्त, चोट, बुखार, सूजन, रक्तचाप।', 'Blood, injury, fever, inflammation, blood pressure.')),
}

PYEAR = {
    1: ('नई शुरुआत का वर्ष: नया काम, नई जगह, नए निर्णय। जो शुरू करेंगे वह अगले नौ वर्ष की दिशा तय करेगा।', 'A year of new starts: new work, new place, new decisions. What you begin now sets the direction for nine years.'),
    2: ('धीमा, धैर्य का वर्ष: साझेदारी, रिश्ते और इंतज़ार। ज़बरदस्ती से बात बिगड़ेगी।', 'A slow year of patience: partnerships, relationships and waiting. Forcing things will spoil them.'),
    3: ('बढ़त और मेल-जोल का वर्ष: पढ़ाई, प्रचार, नए लोग। खर्च पर नज़र रखें।', 'A year of growth and contacts: study, visibility, new people. Watch spending.'),
    4: ('मेहनत और ढाँचा बनाने का वर्ष: काम अधिक, फल धीमा। अचानक अड़चनें आ सकती हैं।', 'A year of hard work and building foundations: more work, slower reward. Sudden hurdles can come.'),
    5: ('बदलाव और गति का वर्ष: यात्रा, नौकरी या जगह बदलना। जल्दबाज़ी के सौदे से बचें।', 'A year of change and movement: travel, changing job or place. Avoid hasty deals.'),
    6: ('घर-परिवार और जिम्मेदारी का वर्ष: विवाह, घर, परिवार की ज़रूरतें केंद्र में।', 'A year of home, family and duty: marriage, house and family needs come first.'),
    7: ('भीतर देखने का वर्ष: सीखना, आत्म-चिंतन, स्वास्थ्य पर ध्यान। बड़े जोखिम न लें।', 'A year of looking inward: learning, reflection, health. Do not take big risks.'),
    8: ('धन, अधिकार और कर्म-फल का वर्ष: मेहनत का हिसाब मिलता है, अच्छा भी और कड़ा भी।', 'A year of money, authority and results: past effort is repaid, good and hard alike.'),
    9: ('समापन का वर्ष: पुराना छोड़ें, हिसाब बराबर करें। नई बड़ी शुरुआत अगले वर्ष के लिए रखें।', 'A year of endings: let go of the old, settle accounts. Save big new starts for next year.'),
}

_REL = {'friend': ('मेल खाते हैं', 'agree with each other'), 'neutral': ('न मित्र न शत्रु हैं', 'are neither friends nor opponents'),
        'enemy': ('आपस में टकराते हैं', 'pull against each other')}


def numerology(birth, name_en, lagna_lord, F=None, now=None, years=10):
    """Return a dict of numbers + (hi, en) sentences. F (analysis.Facts) lets us compare with the kundali."""
    now = now or dt.datetime.now()
    d = birth.date() if isinstance(birth, dt.datetime) else birth
    m, b, nn = mulank(d), bhagyank(d), name_number(name_en)
    out = dict(mulank=m, bhagyank=b, name=nn, name_total=name_total(name_en),
               planet_m=PLANET[m], planet_b=PLANET[b], planet_n=PLANET.get(nn),
               rel_mb=relation(m, b), rel_mn=relation(m, nn) if nn else None, rel_bn=relation(b, nn) if nn else None,
               years=[(y, personal_year(d, y)) for y in range(now.year, now.year + years)])
    # agreement with the kundali: the birth-number planet vs the ascendant lord, and how strong it is in the chart
    lp = _AS.get(PLANET[m], PLANET[m])
    ll = lagna_lord
    if lp == ll: out['rel_lagna'] = 'friend'
    else:
        out['rel_lagna'] = 'friend' if lp in NF[ll][0] else 'enemy' if lp in NF[ll][1] else 'neutral'
    if F is not None:
        try: out['strength_m'] = F.strong(PLANET[m]) if PLANET[m] in F.P and PLANET[m] not in ('Rahu', 'Ketu') else None
        except Exception:
            _skipped(); out['strength_m'] = None
    return out


def rel_text(r): return _REL.get(r, _REL['neutral'])


# ---------------------------------------------------------------- additions: compound numbers, Lo Shu grid, called name, spellings
# Compound (double) numbers 10 to 52 in the Chaldean tradition; 33 to 52 repeat earlier meanings.
_COMPOUND_BASE = {
    10: ('उतार-चढ़ाव के साथ नाम और पहचान; योजनाएँ पूरी होती हैं।', 'Rise and fall, with a good name; plans tend to be carried out.'),
    11: ('छिपी चुनौतियाँ और दूसरों से धोखे का डर; भरोसा सोच-समझकर करें।', 'Hidden trials and a risk of being let down by others; trust with care.'),
    12: ('दूसरों के लिए त्याग; कभी-कभी दूसरों की योजनाओं का बोझ उठाना पड़ता है।', 'Sacrifice for others; at times you carry the weight of other people’s plans.'),
    13: ('बदलाव और उथल-पुथल का अंक; यह अशुभ नहीं, पुराने को बदलने की शक्ति है।', 'A number of change and upheaval; not unlucky, rather the power to replace the old.'),
    14: ('गति, यात्रा और व्यापार; जोखिम और सट्टे से सावधान।', 'Movement, travel and trade; be careful with risk and speculation.'),
    15: ('आकर्षण और बोलने की कला; धन और सहायता मिलती है।', 'Charm and a gift with words; money and help tend to come.'),
    16: ('अचानक झटके का संकेत; योजनाएँ पहले से पक्की रखें।', 'A sign of sudden setbacks; keep plans settled well in advance.'),
    17: ('कठिनाइयों से ऊपर उठना; स्थायी नाम और सम्मान।', 'Rising above difficulty; a lasting name and respect.'),
    18: ('टकराव और विवाद का अंक; झगड़ों और धोखे से बचें।', 'A number of conflict; avoid quarrels and deception.'),
    19: ('सफलता, मान और प्रसन्नता का अंक।', 'A number of success, honour and happiness.'),
    20: ('नई जागृति और नए उद्देश्य; देर से मिलने वाली सफलता।', 'A new awakening and new purpose; success that comes later.'),
    21: ('संघर्ष के बाद सफलता और उन्नति।', 'Success and advancement after struggle.'),
    22: ('भ्रम और गलत निर्णय का डर; दूसरों की सलाह परखकर लें।', 'A risk of illusion and wrong judgement; weigh other people’s advice.'),
    23: ('बड़ों और अधिकारियों से सहायता; सफलता का अंक।', 'Help from seniors and people in authority; a number of success.'),
    24: ('प्रेम, धन और प्रभावशाली लोगों से सहायता।', 'Love, money and help from influential people.'),
    25: ('अनुभव से मिली शक्ति; परीक्षाओं के बाद सफलता।', 'Strength gained through experience; success after tests.'),
    26: ('साझेदारी में सावधानी; दूसरों के कारण हानि का डर।', 'Care in partnerships; a risk of loss through others.'),
    27: ('अधिकार और रचनात्मक काम का फल।', 'Authority, and reward for creative work.'),
    28: ('विरोधाभास; दूसरों पर भरोसे से हानि और फिर से शुरुआत।', 'Contradictions; loss through trusting others, then a fresh start.'),
    29: ('अनिश्चितता और रिश्तों में परीक्षा।', 'Uncertainty and tests in relationships.'),
    30: ('गहरी सोच और मानसिक श्रेष्ठता; एकांतप्रियता।', 'Deep thought and a strong mind; a liking for solitude.'),
    31: ('गहरी सोच, पर दूसरों से दूरी और अकेलापन।', 'Deep thought, with distance from others and loneliness.'),
    32: ('लोगों को जोड़ने की शक्ति; अपने विवेक पर चलें तो सफलता।', 'A gift for bringing people together; success when you follow your own judgement.'),
    37: ('अच्छी साझेदारी, मित्रता और प्रेम।', 'Good partnerships, friendship and love.'),
    43: ('क्रांति और उथल-पुथल; व्यवस्था बदलने वाला अंक।', 'Revolution and upheaval; a number that changes systems.'),
    51: ('योद्धा का अंक; अचानक उन्नति, पर विरोधियों से सावधान।', 'The warrior’s number; sudden advancement, with care about opponents.'),
}
_COMPOUND_SAME = {33: 24, 34: 25, 35: 26, 36: 27, 38: 29, 39: 30, 40: 31, 41: 32, 42: 24, 44: 26, 45: 27, 46: 37,
                  47: 29, 48: 30, 49: 31, 50: 32, 52: 43}


def compound_meaning(n):
    """(hi, en) for a compound number 10..52, else None."""
    n = int(n or 0)
    if n > 52 or n < 10:
        return None
    return _COMPOUND_BASE.get(_COMPOUND_SAME.get(n, n))


def lo_shu(d):
    """Lo Shu grid counts from the birth date digits plus the birth and life-path numbers (common Indian practice)."""
    digits = [int(x) for x in f'{d.day:02d}{d.month:02d}{d.year}' if x != '0'] + [mulank(d), bhagyank(d)]
    count = {k: digits.count(k) for k in range(1, 10)}
    planes = {
        'mental': (4, 9, 2), 'emotional': (3, 5, 7), 'practical': (8, 1, 6),
        'thought': (4, 3, 8), 'will': (9, 5, 1), 'action': (2, 7, 6),
    }
    full = [k for k, cells in planes.items() if all(count[c] for c in cells)]
    empty = [k for k, cells in planes.items() if not any(count[c] for c in cells)]
    return dict(count=count, missing=[k for k in range(1, 10) if not count[k]],
                repeated=[k for k in range(1, 10) if count[k] >= 3], full=full, empty=empty)


LOSHU_ROWS = ((4, 9, 2), (3, 5, 7), (8, 1, 6))
PLANE_TXT = {
    'mental': ('विचार-पंक्ति (4-9-2) पूरी: सोचने-समझने की अच्छी क्षमता।', 'Mental row (4-9-2) complete: a good thinking mind.'),
    'emotional': ('भावना-पंक्ति (3-5-7) पूरी: भावनात्मक संतुलन।', 'Emotional row (3-5-7) complete: emotional balance.'),
    'practical': ('व्यवहार-पंक्ति (8-1-6) पूरी: व्यावहारिक और ज़मीन से जुड़े।', 'Practical row (8-1-6) complete: practical and grounded.'),
    'thought': ('योजना-स्तंभ (4-3-8) पूरा: योजना बनाने में कुशल।', 'Planning column (4-3-8) complete: good at planning.'),
    'will': ('इच्छा-शक्ति स्तंभ (9-5-1) पूरा: दृढ़ निश्चय।', 'Will column (9-5-1) complete: firm determination.'),
    'action': ('कर्म-स्तंभ (2-7-6) पूरा: विचार को काम में बदलने की क्षमता।', 'Action column (2-7-6) complete: turns ideas into action.'),
}
MISSING_TXT = {
    1: ('1 नहीं: अपनी बात कहने में झिझक।', '1 missing: some hesitation in speaking up for yourself.'),
    2: ('2 नहीं: धैर्य और संवेदनशीलता पर काम करें।', '2 missing: patience and sensitivity need work.'),
    3: ('3 नहीं: कल्पना और आत्मविश्वास पर काम करें।', '3 missing: imagination and confidence need work.'),
    4: ('4 नहीं: व्यवस्था और अनुशासन पर काम करें।', '4 missing: order and discipline need work.'),
    5: ('5 नहीं: संतुलन और लचीलापन पर काम करें।', '5 missing: balance and flexibility need work.'),
    6: ('6 नहीं: घर-परिवार की जिम्मेदारी पर ध्यान दें।', '6 missing: give attention to home and family duties.'),
    7: ('7 नहीं: अनुभव से सीखने में समय लगता है।', '7 missing: learning from experience takes time.'),
    8: ('8 नहीं: धन के मामलों में सावधानी और व्यवस्था रखें।', '8 missing: be careful and orderly with money.'),
    9: ('9 नहीं: लक्ष्य और महत्वाकांक्षा पर ध्यान दें।', '9 missing: give attention to goals and ambition.'),
}


def personal_month(d, year, month): return root(personal_year(d, year) + month)
def personal_day(d, day): return root(personal_month(d, day.year, day.month) + day.day)


def spelling_options(name, targets, limit=3):
    """Optional spellings (one letter doubled or a vowel added to one word) whose name number is in targets.
    Offered only as an option for those who want it; numerology gives no proof that a spelling changes anything."""
    words = (name or '').split()
    if not words:
        return []
    seen, out = set(), []
    for wi, w in enumerate(words):
        cands = []
        for i, ch in enumerate(w):
            nxt = w[i + 1:i + 2].lower(); prv = w[i - 1:i].lower() if i else ''
            if ch.isalpha() and ch.lower() not in (nxt, prv):
                cands.append(w[:i + 1] + ch.lower() + w[i + 1:])          # double one letter
        for v in ('a', 'h', 'e'):
            cands.append(w + v)                                          # add a soft ending
        for c in cands:
            alt = ' '.join(words[:wi] + [c] + words[wi + 1:])
            n = name_number(alt)
            if alt.lower() not in seen and n in targets:
                seen.add(alt.lower())
                out.append((alt, name_total(alt), n))
            if len(out) >= limit:
                return out
    return out


def numerology_plus(birth, name_en, called_name=None):
    """Extra facts for the numerology chapter: compound numbers, Lo Shu grid, called name, spellings, this month and today."""
    d = birth.date() if isinstance(birth, dt.datetime) else birth
    m, b = mulank(d), bhagyank(d)
    tot = name_total(name_en)
    out = dict(name_compound=tot if 10 <= tot <= 52 else None, name_compound_txt=compound_meaning(tot),
               day_compound=d.day if d.day >= 10 else None, day_compound_txt=compound_meaning(d.day),
               loshu=lo_shu(d))
    if called_name and called_name.strip() and called_name.strip().lower() != (name_en or '').strip().lower():
        cn = name_number(called_name)
        out['called'] = dict(name=called_name.strip(), number=cn, total=name_total(called_name),
                             rel_m=relation(m, cn) if cn else None)
    good = sorted({k for k in range(1, 10) if relation(m, k) == 'friend' and relation(b, k) != 'enemy'})
    nn = name_number(name_en)
    if nn and nn not in good:
        out['spellings'] = spelling_options(name_en, set(good))
        out['good_numbers'] = good
    return out


PMONTH = {
    1: ('नई शुरुआत के लिए अच्छा महीना।', 'A good month to start something new.'),
    2: ('धैर्य, साझेदारी और बातचीत का महीना।', 'A month for patience, partnership and talking things through.'),
    3: ('सीखने, लिखने-बोलने और मेलजोल का महीना।', 'A month for learning, expressing yourself and meeting people.'),
    4: ('मेहनत, व्यवस्था और बकाया काम पूरा करने का महीना।', 'A month for hard work, order and finishing pending tasks.'),
    5: ('बदलाव, यात्रा और नए अवसरों का महीना; जल्दबाज़ी से बचें।', 'A month of change, travel and new openings; avoid haste.'),
    6: ('घर, परिवार और जिम्मेदारियों का महीना।', 'A month for home, family and duties.'),
    7: ('आराम, आत्म-चिंतन और सेहत पर ध्यान का महीना।', 'A month for rest, reflection and health.'),
    8: ('धन, काम और नतीजों पर ध्यान का महीना।', 'A month to focus on money, work and results.'),
    9: ('पुराना निपटाने और समेटने का महीना।', 'A month to finish and clear old matters.'),
}
