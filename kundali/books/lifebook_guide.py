"""Reader-first companion to the Life Book; facts are read from the existing engine.

No new Jyotish calculations or probability estimates are introduced here.
All interpretations and practical reflection prompts are distinctly labelled.
"""
from .reading import X_PL

QUESTIONS = {
    'career': ('नौकरी या व्यवसाय? काम में आगे कैसे बढ़ें?', 'Job or business? How can I move forward at work?'),
    'money': ('आय, बचत और कर्ज़ कैसे संभालें?', 'How should I think about earning, saving and debt?'),
    'marriage': ('विवाह और रिश्तों में क्या समझना ज़रूरी है?', 'What should I understand about marriage and relationships?'),
    'education': ('किस तरह की पढ़ाई और कौशल पर ध्यान दूँ?', 'What kind of study and skills should I focus on?'),
    'children': ('परिवार और बच्चों की ज़िम्मेदारियाँ कैसे संभालें?', 'How can I support my family and children?'),
    'property': ('घर, ज़मीन और संपत्ति के फैसलों में क्या ध्यान रखें?', 'What should I consider about home and property?'),
    'foreign': ('दूर जाने या विदेश में काम के बारे में क्या सोचें?', 'What should I consider about relocation or work abroad?'),
    'health': ('अपनी सेहत और दिनचर्या पर कैसे ध्यान दूँ?', 'How can I look after my well-being?'),
    'mind': ('मन की शांति और तनाव को कैसे संभालें?', 'How can I manage stress and find balance?'),
    'conflict': ('कर्ज़ या विवाद में कौन-से व्यावहारिक कदम उपयोगी हैं?', 'What practical steps help with debt or disputes?'),
    'family': ('परिवार के साथ संबंधों में क्या ध्यान रखें?', 'What should I consider in family relationships?'),
}
TOPICS = {
    'family': (4, 'परिवार का सहयोग', 'Family support', 'बच्चे के साथ समय बिताएँ, उसे सुनें और सुरक्षित, प्यार भरा माहौल दें।', 'Spend time with the child, listen to them and offer a safe, caring environment.'),
    'career': (10, 'काम और करियर', 'Work and career', 'अपने कौशल, अनुभव और उपलब्ध अवसरों की तुलना करें। बड़ा बदलाव करने से पहले छोटे स्तर पर आज़माएँ।', 'Compare your skills, experience and opportunities. Try small experiments before making a major change.'),
    'money': (2, 'आय और बचत', 'Income and savings', 'आय-खर्च लिखें। ज़रूरी खर्च और कर्ज़ की सूची बनाएँ; बड़ा आर्थिक फैसला योग्य सलाहकार से जाँचें।', 'Track income and costs, list essential expenses and debts, and check major financial decisions with a qualified adviser.'),
    'marriage': (7, 'विवाह और रिश्ते', 'Marriage and relationships', 'अपेक्षाएँ, सम्मान, सहमति और संवाद पर ध्यान दें। केवल कुंडली से साथी या विवाह का फैसला न लें।', 'Discuss expectations, respect, consent and communication. Never decide on a partner or marriage from a chart alone.'),
    'education': (4, 'पढ़ाई और कौशल', 'Learning and skills', 'अपनी रुचि व योग्यता के आधार पर सीखने का लक्ष्य बनाकर नियमित अभ्यास करें।', 'Choose a learning goal based on your interests and ability; practise consistently.'),
    'children': (5, 'बच्चे और देखभाल', 'Children and care', 'बच्चों की अपनी रुचि और विकास का सम्मान करें। गर्भधारण, संतान या स्वास्थ्य के बारे में कुंडली से निर्णय न लें।', 'Respect each child’s interests and development. A chart cannot determine fertility, a child’s future or health.'),
    'property': (4, 'घर और संपत्ति', 'Home and property', 'बजट, दस्तावेज़ और कानूनी जाँच को प्राथमिकता दें।', 'Prioritise budget, paperwork and independent legal checks.'),
    'foreign': (12, 'यात्रा और बदलाव', 'Travel and relocation', 'नौकरी, वीज़ा, खर्च और परिवार की ज़रूरतें जाँचें।', 'Check work prospects, visa eligibility, costs and family needs.'),
    'health': (1, 'सेहत और दिनचर्या', 'Well-being and routine', 'रोज़मर्रा की आदतों पर ध्यान दें; किसी भी लक्षण या चिंता पर डॉक्टर से सलाह लें।', 'Focus on your daily habits. Speak to a qualified clinician about symptoms or concerns.'),
    'mind': (4, 'भावनाएँ और आराम', 'Emotional balance', 'आराम, नींद और भरोसेमंद लोगों से बात करने को जगह दें। मानसिक स्वास्थ्य की चिंता पर विशेषज्ञ से बात करें।', 'Make space for rest, sleep and trusted people. Seek professional support for mental-health concerns.'),
    'conflict': (6, 'विवाद और कर्ज़', 'Disputes and debt', 'दस्तावेज़ संभालकर रखें और योग्य कानूनी या वित्तीय सलाह लें।', 'Keep documents organised and seek qualified legal or financial guidance.'),
}
LEVEL_TEXT = {
    'very strong': ('अधिक सहायक संकेत', 'More supportive indications'),
    'strong': ('सहायक संकेत', 'Supportive indications'),
    'mixed': ('मिले-जुले संकेत', 'Mixed indications'),
    'weak': ('अधिक ध्यान के संकेत', 'A theme for extra attention'),
    'hard': ('अधिक ध्यान के संकेत', 'A theme for extra attention'),
}

def anchor(F, key, T, P):
    """Display existing calculated lord/house, not an invented rule or reading."""
    h, hi, en, _, _ = TOPICS[key]
    p = F.lord(h)
    house = F.h_of(p)
    return P(f'{hi}: {h}वें भाव का स्वामी {X_PL(p)[0]} जन्म-कुंडली के {house}वें भाव में है।',
             f'{en}: The planet ruling house {h}, {p}, is in birth-chart house {house}.')


def career_hint(jvb, P):
    """Read the existing job_vs_business result; no second judgement."""
    side = (jvb or {}).get('side')
    wording = {
        'service': ('इस पारंपरिक गणना का झुकाव नौकरी या संस्था में काम की ओर है।', 'This traditional model leans towards salaried or organisational work.'),
        'job': ('इस पारंपरिक गणना का झुकाव नौकरी या संस्था में काम की ओर है।', 'This traditional model leans towards salaried or organisational work.'),
        'business': ('इस पारंपरिक गणना का झुकाव स्वतंत्र काम या व्यवसाय की ओर है।', 'This traditional model leans towards independent work or business.'),
        'mixed': ('इस पारंपरिक गणना में नौकरी और व्यवसाय का कोई स्पष्ट झुकाव नहीं है।', 'This traditional model does not show a clear preference between employment and business.'),
    }.get(side)
    if not wording:
        return ''
    return f'<p><b>{P(*wording)}</b> {P("यह योग्यता या सफलता का आकलन नहीं है।", "This is not a measure of ability or success.")}</p>'


def summary(F, R, E, areas, T, P, lg, rng):
    periods = R.current()
    main = next(iter(periods), None)
    sub = periods[1] if len(periods) > 1 else None
    parts = [f'<p class="note">{P("पहले अपने सवाल चुनें। ये ज्योतिष के पारंपरिक संकेत हैं, निश्चित भविष्य नहीं। ग्रहों की स्थिति गणना है; उनका अर्थ एक विश्वास-आधारित व्याख्या है।", "Start with your questions. These are traditional astrological indications, not guaranteed outcomes. Planet positions are calculated; their meanings are belief-based interpretations.")}</p>']
    blocks = []
    for label, period in [(('मुख्य दशा · लंबा अध्याय', 'Mahadasha · main period'), main),
                          (('उप-दशा · छोटा अध्याय', 'Antardasha · sub-period'), sub)]:
        if period:
            blocks.append(f'<div><span class="small">{T(*label)}</span><strong>{T(*X_PL(period[0]))}</strong><span>{lg.d(period[1])} – {lg.d(period[2])}</span></div>')
    sat = R.saturn()
    if sat is None:
        sattext = T('गोचर की जानकारी उपलब्ध नहीं', 'Transit information unavailable')
        detail = T('विस्तार नीचे देखें।', 'See the detailed section.')
    elif sat.get('on') and sat.get('kind') == 'sade':
        phase = sat.get('phase')
        sattext = T(f'साढ़ेसाती · चरण {phase}', f'Sade Sati · phase {phase}')
        detail = (T('इस चरण की अगली गोचर सीमा: ', 'Next transit boundary for this phase: ') + lg.d(sat['end'])) if sat.get('end') else T('सीमा उपलब्ध नहीं।', 'Boundary unavailable.')
    else:
        sattext = T('साढ़ेसाती अभी सक्रिय नहीं', 'Sade Sati not active now')
        if sat.get('next'):
            detail = T('अगला गणितीय कालखंड: ', 'Next calculated interval: ') + rng(*sat['next'])
        else:
            detail = T('अगली अवधि उपलब्ध नहीं।', 'Next interval unavailable.')
    blocks.append(f'<div><span class="small">{T("शनि का गोचर", "Saturn transit")}</span><strong>{sattext}</strong><span>{detail}</span></div>')
    parts.append(f'<div class="lb7-periods">{"".join(blocks)}</div>')
    parts.append(f'<p class="small">{P("ये दशा और गोचर की गणना की तिथियाँ हैं। इनका बदलना किसी खास घटना या परेशानी के खत्म होने की गारंटी नहीं।", "These dates mark calculated periods and transits. A change does not guarantee a specific event or the end of a difficulty.")} <a href="#now">{T("वर्तमान दशा का विवरण", "More on current periods")}</a></p>')
    cards = []
    child = bool(F.child)
    if child:
        parts.append(f'<p class="note">{P("यह बच्चे की कुंडली है। मुख्य ध्यान सीखने, खेल, परिवार के सहयोग और स्वस्थ दिनचर्या पर है। नौकरी, विवाह, धन या संतान के भविष्य की व्याख्या वयस्क होने पर ही विचार के लिए रखें।", "This is a child’s chart. Focus on learning, play, family support and healthy routines. Leave adult life topics such as jobs, marriage, wealth and parenthood until adulthood.")}</p>')
    for key in (('education', 'family') if child else ('career', 'money', 'marriage', 'education', 'children', 'property', 'foreign')):
        _, hi, en, action_hi, action_en = TOPICS[key]
        label = LEVEL_TEXT.get(areas[key]['level'], LEVEL_TEXT['mixed']) if key in areas and not child else ('सीखने और सहयोग का विषय', 'Learning and support theme')
        if key == 'children':
            label = ('देखभाल और परिवार का विषय', 'Family and care theme')
        hint = career_hint(E.get('jvb'), P) if key == 'career' and not child else ''
        cards.append(f'<article class="lb7-topic"><h3><a href="#q-{key}">{T(hi,en)}</a></h3>'
                     f'<p class="lb7-label">{T(*label)}</p><p class="small">{anchor(F,key,T,P)}</p>'
                     f'{hint}<p>{P(action_hi,action_en)}</p></article>')
    for key in ('health', 'mind'):
        _, hi, en, action_hi, action_en = TOPICS[key]
        if child:
            action_hi, action_en = (('बच्चे की नींद, खेल और आराम का संतुलन रखें। देखभाल के सवाल बाल-चिकित्सक से पूछें।', 'Support a balance of sleep, play and rest. Ask a paediatrician about care concerns.') if key == 'health' else ('बच्चे को अपनी भावनाएँ बताने की जगह दें और बिना लेबल दिए उसके अनुभव सुनें।', 'Give the child space to express feelings and listen without labelling them.'))
        cards.append(f'<article class="lb7-topic"><h3><a href="#q-{key}">{T(hi,en)}</a></h3>'
                     f'<p>{P(action_hi,action_en)}</p></article>')
    parts.append(f'<div class="lb7-topics">{"".join(cards)}</div>')
    return ''.join(parts)

def glossary(T, P):
    terms = [
        ('लग्न', 'Rising sign (Lagna)', 'जन्म के समय पूर्व में उदय होती राशि।', 'The zodiac sign rising in the east at the recorded birth time.'),
        ('भाव', 'House (Bhava)', 'कुंडली का एक भाग, जिससे जीवन के विषय जोड़े जाते हैं।', 'A section of the chart linked to a life topic in tradition.'),
        ('भाव स्वामी', 'House ruler', 'उस भाव की राशि का स्वामी ग्रह।', 'The planet that traditionally rules the sign in that house.'),
        ('महादशा / अंतर्दशा', 'Mahadasha / Antardasha', 'गणितीय क्रम के लंबे और छोटे ग्रह-काल।', 'The longer and shorter planetary periods in the calculated timeline.'),
        ('गोचर / साढ़ेसाती', 'Transit / Sade Sati', 'गोचर वर्तमान ग्रह-स्थिति है; साढ़ेसाती चंद्र राशि के पास शनि का पारंपरिक काल है, बीच में विराम हो सकता है।', 'A transit is a present planetary position; Sade Sati is a traditional Saturn phase around the natal Moon sign and may have pauses.'),
        ('योग / दोष', 'Yoga / Dosha', 'ज्योतिष के नियमों के अनुसार ग्रह-स्थिति के विशेष मेल। नाम से अच्छा या बुरा परिणाम तय नहीं होता।', 'Named traditional patterns of placements; their labels cannot determine a good or bad outcome.'),
    ]
    return '<dl class="lb7-glossary">' + ''.join(f'<dt>{T(a,b)}</dt><dd>{P(c,d)}</dd>' for a,b,c,d in terms) + '</dl>'

CSS = """
.lb7-periods{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:3mm;margin:3mm 0}
.lb7-periods>div,.lb7-topic{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:3.5mm;min-width:0;break-inside:avoid}
.lb7-periods span,.lb7-periods strong{display:block;overflow-wrap:anywhere}.lb7-periods strong{font-family:var(--serif);font-size:var(--f-h3);color:var(--acc);margin:1mm 0}
.lb7-topics{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:3mm;margin-top:4mm}
.lb7-topic h3{margin:0 0 2mm}.lb7-topic h3 a{text-decoration:underline;text-underline-offset:3px}.lb7-topic p:last-child{margin-bottom:0}
.lb7-label{font-weight:700;color:var(--acc);font-size:var(--f-cap);margin-bottom:1.5mm}
.lb7-glossary{display:grid;grid-template-columns:1fr 2fr;gap:2mm;padding:0}.lb7-glossary dt{font-weight:700;color:var(--acc)}.lb7-glossary dd{margin:0}
@media(max-width:600px){.lb7-periods,.lb7-topics,.lb7-glossary{grid-template-columns:1fr}.lb7-glossary dd{margin-bottom:2mm}.lb7-topic a{display:inline-block;min-height:24px}}
@media print{.lb7-periods{grid-template-columns:repeat(3,minmax(0,1fr))}.lb7-topics{grid-template-columns:repeat(2,minmax(0,1fr))}.lb7-glossary{grid-template-columns:1fr 2fr}.lb7-topic a{text-decoration:none}.lb7-topic{break-inside:avoid}#answers .card{break-inside:auto}#answers h3{break-after:avoid}}
"""

YOGA_NAMES = {
    'gajakesari': ('गजकेसरी योग', 'Gaja Kesari Yoga'),
    'budhaditya': ('बुधादित्य योग', 'Budhaditya Yoga'),
    'ruchaka': ('रुचक योग', 'Ruchaka Yoga'),
    'bhadra': ('भद्र योग', 'Bhadra Yoga'),
    'hamsa': ('हंस योग', 'Hamsa Yoga'),
    'malavya': ('मालव्य योग', 'Malavya Yoga'),
    'shasha': ('शश योग', 'Shasha Yoga'),
    'chandramangala': ('चंद्र-मंगल योग', 'Chandra Mangala Yoga'),
    'raja': ('राज योग', 'Raja Yoga'),
    'yogakaraka': ('योगकारक ग्रह', 'Yogakaraka planet'),
    'dharmakarma': ('धर्म-कर्म योग', 'Dharma Karma Yoga'),
    'dhana': ('धन योग', 'Dhana Yoga'),
    'viparita': ('विपरीत योग', 'Viparita Yoga'),
    'neechabhanga': ('नीचभंग योग', 'Neechabhanga'),
    'parivartana': ('परिवर्तन योग', 'Parivartana Yoga'),
    'adhi': ('अधि योग', 'Adhi Yoga'),
    'durudhara': ('दुरुधरा योग', 'Durudhara Yoga'),
    'sunapha': ('सुनफा योग', 'Sunapha Yoga'),
    'anapha': ('अनफा योग', 'Anapha Yoga'),
    'amala': ('अमल योग', 'Amala Yoga'),
    'lakshmi': ('लक्ष्मी योग', 'Lakshmi Yoga'),
    'saraswati': ('सरस्वती योग', 'Saraswati Yoga'),
}

def patterns(F, T, P):
    """Report only patterns returned by existing rules; a short non-exhaustive list."""
    from ..manglik import label
    found = list(dict.fromkeys(k for k, detail in F.yogas() if k in YOGA_NAMES))
    names = ', '.join(T(*YOGA_NAMES[k]) for k in found)
    patterns = names or T('इस सूची के नियमों से कोई मेल नहीं मिला।', 'No match under the rules in this list.')
    m = F.manglik()
    ms = T(label(m, 'hi'), label(m, 'en')) if not F.child else T('बच्चे के लिए विवाह-संबंधी व्याख्या लागू नहीं की जाती।', 'Marriage-related interpretation is not applied to a child.')
    ks = F.kaalsarp()
    node = {'kaal_sarp': ('काल सर्प पैटर्न', 'Kaal Sarp pattern'),
            'kaal_amrit': ('काल अमृत पैटर्न', 'Kaal Amrit pattern')}.get(ks.get('type'), ('नहीं मिला', 'Not flagged'))
    return (f'<p>{P("नीचे दिए गए नाम इस कुंडली की गणितीय स्थिति और ऐप के पारंपरिक नियमों से निकले हैं। ये सफलता, भय या किसी घटना का प्रमाण नहीं हैं।", "These names come from the calculated placements and the app’s traditional rules. They are not evidence of success, danger or a future event.")}</p>'
            f'<div class="card"><h3>{T("नियमों में मिले योग", "Named patterns detected")}</h3><p>{patterns}</p>'
            f'<h3>{T("मांगलिक स्थिति", "Manglik indication")}</h3><p>{ms}. {P("मंगल की जाँच लग्न, चंद्र और शुक्र से की गई है; शास्त्रीय परिहार भी शामिल हैं।", "Mars is checked from the rising sign, Moon and Venus, including the app’s traditional exceptions.")}</p>'
            f'<h3>{T("राहु-केतु पैटर्न", "Lunar node pattern")}</h3><p>{T(*node)}. {P("इस नियम की परंपराओं में अलग व्याख्याएँ हैं।", "Traditions disagree on how much weight to give this rule.")}</p></div>'
            f'<p class="note">{P("इन नामों से डरने, महँगे उपाय खरीदने या रिश्ते और स्वास्थ्य के फैसले बदलने की ज़रूरत नहीं है। सरल अभ्यास वैकल्पिक हैं।", "There is no need to fear these labels, buy costly remedies or change relationship or health decisions because of them. Simple practices are optional.")} <a href="#practices">{T("वैकल्पिक अभ्यास", "Optional practices")}</a></p>')
