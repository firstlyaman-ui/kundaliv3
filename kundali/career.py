"""Career finder: weighs the 10th house and its lord, planets in and aspecting the 10th, the Amatyakaraka,
the career chart (D10) and, lightly, the birth number, and names the fields that fit with the reasons."""
from .engine import LORD, PL

SEVEN = ('Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn')
SPECIAL = {'Mars': (4, 7, 8), 'Jupiter': (5, 7, 9), 'Saturn': (3, 7, 10)}   # nodes: 7th only, their other aspects are disputed

FIELDS = {
    'Sun': (['सरकारी सेवा और प्रशासन', 'प्रबंधन और नेतृत्व', 'राजनीति और सार्वजनिक जीवन', 'चिकित्सा (हृदय, नेत्र)'],
            ['government service and administration', 'management and leadership', 'politics and public life', 'medicine (heart, eyes)']),
    'Moon': (['नर्सिंग और देखभाल', 'आतिथ्य, भोजन और डेयरी', 'जनसंपर्क और बिक्री', 'मनोविज्ञान और परामर्श'],
             ['nursing and care work', 'hospitality, food and dairy', 'public relations and retail', 'psychology and counselling']),
    'Mars': (['इंजीनियरिंग और तकनीकी काम', 'सेना, पुलिस और सुरक्षा', 'सर्जरी और खेल', 'ज़मीन-जायदाद और निर्माण'],
             ['engineering and technical work', 'army, police and security', 'surgery and sport', 'real estate and construction']),
    'Mercury': (['व्यापार और वाणिज्य', 'लेखा, बैंकिंग और डेटा', 'लेखन, मीडिया और संचार', 'सॉफ़्टवेयर और आईटी'],
                ['trade and commerce', 'accounts, banking and data', 'writing, media and communication', 'software and IT']),
    'Jupiter': (['अध्यापन और शिक्षा', 'कानून और न्याय', 'वित्त सलाह और बैंकिंग', 'धार्मिक और परामर्श का काम'],
                ['teaching and education', 'law and the judiciary', 'financial advice and banking', 'religious and advisory work']),
    'Venus': (['कला, संगीत और डिज़ाइन', 'फ़ैशन, सौंदर्य और मनोरंजन', 'होटल, यात्रा और विलासिता', 'वाहन और सजावट का व्यापार'],
              ['art, music and design', 'fashion, beauty and entertainment', 'hotels, travel and luxury goods', 'the vehicle and décor trade']),
    'Saturn': (['उद्योग, उत्पादन और खनन', 'श्रम, सेवा और बड़ी संस्थाएँ', 'तेल, लोहा और मशीनरी', 'शोध और धीमी, लंबी परियोजनाएँ'],
               ['industry, manufacturing and mining', 'labour, service and large institutions', 'oil, iron and machinery', 'research and long, slow projects']),
    'Rahu': (['तकनीक और नए क्षेत्र', 'विदेश से जुड़ा काम', 'मीडिया, विज्ञापन और राजनीति', 'दवा और रसायन'],
             ['technology and new fields', 'work connected with foreign lands', 'media, advertising and politics', 'pharma and chemicals']),
    'Ketu': (['शोध और गहरी विशेषज्ञता', 'चिकित्सा और वैकल्पिक उपचार', 'आध्यात्मिक काम', 'कोडिंग और सूक्ष्म तकनीक'],
             ['research and deep specialist skills', 'medicine and alternative healing', 'spiritual work', 'coding and fine technical work']),
}
PLANET_HI = dict(Sun='सूर्य', Moon='चंद्र', Mars='मंगल', Mercury='बुध', Jupiter='गुरु', Venus='शुक्र', Saturn='शनि', Rahu='राहु', Ketu='केतु')
NUM_PLANET = {1: 'Sun', 2: 'Moon', 3: 'Jupiter', 4: 'Rahu', 5: 'Mercury', 6: 'Venus', 7: 'Ketu', 8: 'Saturn', 9: 'Mars'}


def _aspects(c, p, house):
    d = (house - c.house(p)) % 12 + 1
    return d == 7 or d in SPECIAL.get(p, ())


def find(c, mulank=None, karakas=None):
    """Return dict(top=[dict(planet, score, reasons=[(hi,en)], fields=(hi list, en list))], lord10, amk)."""
    from .v7.tech import chara_karakas
    score = {p: 0.0 for p in PL}
    why = {p: [] for p in PL}

    def add(p, pts, hi, en):
        score[p] += pts; why[p].append((hi, en))

    l10 = LORD[(c.lagna + 9) % 12]
    add(l10, 3, 'दसवें (काम के) भाव का स्वामी', 'ruler of the 10th house (work)')
    for p in PL:
        if c.house(p) == 10:
            add(p, 2.5, 'दसवें भाव में बैठा है', 'sits in the 10th house')
        elif _aspects(c, p, 10):
            add(p, 1, 'दसवें भाव को देखता है', 'aspects the 10th house')
    amk = (karakas or chara_karakas(c)).get('AmK')
    if amk:
        add(amk, 3, 'कुंडली में काम की अगुवाई करने वाला ग्रह', 'the planet the chart itself ranks as the leader of your work')
    d10_lag = c.varga('Asc', 10); d10_10 = (d10_lag + 9) % 12
    add(LORD[d10_lag], 1.5, 'करियर कुंडली के लग्न का स्वामी', 'ruler of the rising sign of your career chart')
    add(LORD[d10_10], 2, 'करियर कुंडली के कर्म भाव का स्वामी', 'ruler of the work house in your career chart')
    for p in PL:
        if c.varga(p, 10) == d10_10:
            add(p, 1, 'करियर कुंडली के कर्म भाव में', 'in the work house of your career chart')
    moon10 = LORD[(c.sign('Moon') + 9) % 12]
    add(moon10, 1, 'चंद्र से दसवें भाव का स्वामी', 'ruler of the 10th from the Moon')
    if mulank and NUM_PLANET.get(mulank):
        add(NUM_PLANET[mulank], 0.5, f'मूलांक {mulank} का ग्रह', f'planet of birth number {mulank}')
    for p in PL:
        if score[p] <= 0:
            continue
        dg = c.dignity(p)
        if dg in ('exalted', 'own', 'moolatrikona'):
            add(p, 1, 'अपनी या उच्च राशि में, इसलिए मज़बूत', 'strong, in its own or exalted sign')
        elif dg == 'debilitated':
            score[p] -= 1; why[p].append(('नीच राशि में, इसलिए इसके क्षेत्र में मेहनत ज़्यादा लगेगी', 'debilitated, so its fields take more effort'))
        if p in SEVEN and p != 'Sun' and c.combust(p):
            score[p] -= 0.5; why[p].append(('सूर्य के बहुत पास (अस्त)', 'very close to the Sun (combust)'))
    ranked = sorted((p for p in PL if score[p] > 0), key=lambda p: -score[p])[:3]
    top = [dict(planet=p, score=round(score[p], 1), reasons=why[p], fields=FIELDS[p]) for p in ranked]
    return dict(top=top, lord10=l10, amk=amk, sign10=(c.lagna + 9) % 12)


def render(res, T, P):
    """HTML block: the top fields with their reasons."""
    out = [f'<p>{P("करियर के लिए ये ग्रह सबसे अधिक बोलते हैं। हर ग्रह के साथ बताया है कि उसे क्यों चुना गया।", "These planets speak most for your work. Each one lists why it was picked.")}</p><ol class="career">']
    for t in res['top']:
        p = t['planet']; hi_f, en_f = t['fields']
        rs = P('क्यों: ' + '; '.join(r[0] for r in t['reasons']), 'Why: ' + '; '.join(r[1] for r in t['reasons']))
        out.append(f'<li><b>{T(PLANET_HI[p], p)}</b>: {P("; ".join(hi_f), "; ".join(en_f))}<br><span class="small">{rs}</span></li>')
    out.append('</ol>')
    out.append(f'<p class="small">{P("यह दिशा बताता है, फैसला नहीं। अपनी रुचि, पढ़ाई और मौजूदा दशा को साथ रखकर चुनें।", "This shows direction, not a verdict. Choose with your interest, training and the current period in mind.")}</p>')
    return ''.join(out)
