"""Plain-language text bank for the three books. Every entry is (hindi, english).
Rules for writing: say what the chart shows, including the hard parts; give strength and timing; no fear words,
no guarantees, no jargon unless it is explained in the same sentence."""

# ------------------------------------------------------------------ life areas
# key: title, primary house, other houses, significator planets, the timing-window kind in the engine
AREAS = [
    dict(key='self', t=('आप स्वयं: शरीर, आत्मविश्वास, दिशा', 'You: body, confidence and direction'), h=1, oh=(), kar=('Sun',), win=None),
    dict(key='mind', t=('मन, चिंता और शांति', 'Mind, worry and peace'), h=4, oh=(1, 5), kar=('Moon',), win=None),
    dict(key='money', t=('धन: कमाई, बचत, कर्ज़', 'Money: earning, saving, debt'), h=2, oh=(11,), kar=('Jupiter', 'Venus'), win='income'),
    dict(key='career', t=('काम और करियर', 'Work and career'), h=10, oh=(6, 11), kar=('Sun', 'Saturn', 'Mercury'), win='job'),
    dict(key='education', t=('पढ़ाई और कौशल', 'Education and skills'), h=4, oh=(5, 9), kar=('Mercury', 'Jupiter'), win='education'),
    dict(key='marriage', t=('विवाह और रिश्ता', 'Marriage and relationship'), h=7, oh=(2,), kar=('Venus',), win='marriage'),
    dict(key='children', t=('संतान', 'Children'), h=5, oh=(), kar=('Jupiter',), win='child'),
    dict(key='father', t=('पिता', 'Father'), h=9, oh=(), kar=('Sun',), win='father'),
    dict(key='mother', t=('माता', 'Mother'), h=4, oh=(), kar=('Moon',), win='mother'),
    dict(key='siblings', t=('भाई-बहन', 'Brothers and sisters'), h=3, oh=(11,), kar=('Mars',), win='siblings'),
    dict(key='health', t=('स्वास्थ्य', 'Health'), h=1, oh=(6, 8), kar=('Sun', 'Moon'), win='health'),
    dict(key='conflict', t=('विरोधी, कोर्ट-केस और कर्ज़', 'Opponents, legal cases and debt'), h=6, oh=(8,), kar=('Mars', 'Saturn'), win='lean'),
    dict(key='property', t=('घर, ज़मीन और वाहन', 'Home, land and vehicles'), h=4, oh=(), kar=('Mars', 'Venus'), win='property'),
    dict(key='foreign', t=('विदेश और दूर की यात्रा', 'Foreign lands and long travel'), h=12, oh=(9, 3), kar=('Rahu',), win='move'),
    dict(key='friends', t=('मित्र, लाभ और नेटवर्क', 'Friends, gains and network'), h=11, oh=(), kar=('Jupiter',), win=None),
    dict(key='spirit', t=('धर्म, आस्था और भीतर की शांति', 'Faith, purpose and inner peace'), h=9, oh=(12,), kar=('Jupiter', 'Ketu'), win=None),
]
AREA = {a['key']: a for a in AREAS}
AREA_N = {a['key']: i for i, a in enumerate(AREAS)}   # fixed position of each area, used to turn wordings

# short names used inside sentences
ANAME = {
    'self': ('आपके व्यक्तित्व और दिशा', 'your personality and direction'), 'mind': ('आपके मन की शांति', 'your peace of mind'),
    'money': ('आपका धन', 'your money'), 'career': ('आपका करियर', 'your career'), 'education': ('आपकी पढ़ाई', 'your education'),
    'marriage': ('आपका विवाह', 'your marriage'), 'children': ('संतान का सुख', 'children'), 'father': ('पिता का पक्ष', 'your father'),
    'mother': ('माता का पक्ष', 'your mother'), 'siblings': ('भाई-बहन का पक्ष', 'your siblings'), 'health': ('आपका स्वास्थ्य', 'your health'),
    'conflict': ('विरोध और कर्ज़ का पक्ष', 'opponents and debt'), 'property': ('घर-संपत्ति', 'home and property'),
    'foreign': ('विदेश का योग', 'foreign links'), 'friends': ('लाभ और मित्र', 'gains and friends'), 'spirit': ('आस्था और भाग्य', 'faith and luck'),
}

# house -> what that part of life means (used when a planet "runs" one area but sits in another)
HOUSE_MEANS = {
    1: ('आपके अपने प्रयास और व्यक्तित्व', 'your own effort and personality'), 2: ('परिवार, वाणी और जमा धन', 'family, speech and savings'),
    3: ('साहस, भाई-बहन और अपनी मेहनत', 'courage, siblings and your own effort'), 4: ('घर, माता और मन की शांति', 'home, mother and peace of mind'),
    5: ('बुद्धि, संतान और पूर्व पुण्य', 'intelligence, children and past merit'), 6: ('संघर्ष, रोग, कर्ज़ और प्रतियोगिता', 'struggle, illness, debt and competition'),
    7: ('जीवनसाथी, साझेदारी और लोगों से व्यवहार', 'spouse, partnerships and public dealings'), 8: ('अचानक बदलाव, रुकावट और छिपी बातें', 'sudden change, obstacles and hidden matters'),
    9: ('भाग्य, पिता, गुरु और धर्म', 'luck, father, teachers and faith'), 10: ('करियर, पद और प्रतिष्ठा', 'career, position and reputation'),
    11: ('लाभ, आय और इच्छा-पूर्ति', 'gains, income and fulfilled wishes'), 12: ('खर्च, हानि, दूरी और विदेश', 'expense, loss, distance and foreign lands'),
}

# what happens to an area when its ruling planet sits in house X
LORD_IN = {
    1: ('यह आपकी अपनी मेहनत और व्यक्तित्व से जुड़ा है: इसे आप खुद चलाते हैं, और यह आपकी पहचान बनता है।', 'is tied to your own effort and personality: you drive it yourself, and it becomes part of who you are.'),
    2: ('यह परिवार और धन से जुड़ा है: इससे आय आती है या परिवार इसमें शामिल रहता है।', 'is tied to family and money: it brings income, or the family is closely involved.'),
    3: ('इसके लिए आपको स्वयं साहस और पहल करनी होगी; यह अपने प्रयास, बातचीत और छोटी यात्राओं से बनता है।', 'needs your own courage and initiative; it is built through effort, communication and short trips.'),
    4: ('यह घर, माता, संपत्ति और मन की शांति से जुड़ा है; स्थिरता देता है।', 'is tied to home, mother, property and peace of mind; it gives stability.'),
    5: ('यह बुद्धि, संतान और पूर्व पुण्य से जुड़ा है: सामान्यतः सहायक स्थिति।', 'is tied to intelligence, children and past merit: generally a helpful position.'),
    6: ('यह संघर्ष के साथ मिलता है: बीमारी, कर्ज़, विवाद या काम का दबाव इसमें घुला रहता है। यह लड़कर हासिल होता है।', 'comes with struggle: illness, debt, disputes or work pressure are mixed into it. It is won by fighting for it.'),
    7: ('यह साझेदार, जीवनसाथी, व्यापार और लोगों से व्यवहार से जुड़ा है।', 'is tied to partners, your spouse, business and dealing with the public.'),
    8: ('इसमें अचानक बदलाव, देरी और छिपी समस्याएँ आती हैं; स्थिर होने से पहले टूट, रहस्य या झटके संभव हैं।', 'faces sudden changes, delays and hidden problems; there can be breaks, secrets or setbacks before it settles.'),
    9: ('इस पर भाग्य, पिता, गुरु और धर्म की रक्षा है: सबसे अच्छी स्थितियों में से एक।', 'is protected by luck, father, teachers and faith: one of the best positions.'),
    10: ('यह करियर और पद से जुड़ा है: सक्रिय, सबको दिखने वाला।', 'is tied to career and status: active and visible to everyone.'),
    11: ('यह लाभ देता है: इच्छाएँ पूरी होती हैं, आय और संपर्क मदद करते हैं।', 'brings gains: wishes are fulfilled, income and contacts help.'),
    12: ('इसमें खर्च, हानि, दूरी या विदेश जुड़ा है: इसमें पैसा लगता है या यह घर से दूर होता है; अक्सर अधूरा-सा लगता है।', 'involves expense, loss, distance or foreign lands: it costs money or happens far from home, and often feels incomplete.'),
}
LORD_OWN = ('इसका स्वामी ग्रह अपने ही घर में बैठा है: यह पक्ष अपने बल पर खड़ा है।', 'Its ruling planet sits in its own place: this area stands on its own strength.')
DIG_Q = {
    'strong': ('वह ग्रह बलवान है, इसलिए परिणाम ठोस मिलता है।', 'That planet is strong, so the result is solid.'),
    'weak': ('पर वह ग्रह कमज़ोर है, इसलिए परिणाम असली कठिनाई के साथ आता है।', 'But that planet is weak, so the result comes with real difficulty.'),
    'nb': ('वह ग्रह कमज़ोर राशि में है, पर उसे सहारा मिला है: शुरुआत कठिन, बाद में सुधार।', 'That planet is in a weak sign but gets support: a hard start, improving later.'),
    'combust': ('वह सूर्य के बहुत पास होने से दबा है, इसलिए जितना वादा करता है उससे कम देता है।', 'It is overpowered by being too close to the Sun, so it gives less than it promises.'),
}

# generic effect of a planet sitting in an area
PLANET_IN = {
    'Sun': ('सूर्य यहाँ अहं, अधिकार और सरकार का रंग देता है: सम्मान भी, टकराव भी।', 'The Sun here adds ego, authority and government: respect, and also clashes.'),
    'Moon': ('चंद्र यहाँ भावनाएँ और उतार-चढ़ाव लाता है: लोगों का साथ, पर मन बदलता रहता है।', 'The Moon here brings emotion and ups and downs: support from people, but a changing mind.'),
    'Mars': ('मंगल यहाँ जोश और गर्मी देता है: तेज़ी और साहस, पर बहस और जल्दबाज़ी भी।', 'Mars here adds energy and heat: drive and courage, but also arguments and haste.'),
    'Mercury': ('बुध यहाँ बुद्धि, बातचीत और व्यापार जोड़ता है; ज़्यादा सोचने की आदत भी।', 'Mercury here adds intelligence, talk and trade; also a habit of overthinking.'),
    'Jupiter': ('गुरु यहाँ रक्षा, बढ़त और समझदारी देता है: इस पक्ष का सबसे बड़ा सहारा।', 'Jupiter here gives protection, growth and good sense: the biggest support this area has.'),
    'Venus': ('शुक्र यहाँ सुख, प्रेम, कला और धन लाता है; भोग की ओर झुकाव भी।', 'Venus here brings comfort, love, art and money; also a pull towards indulgence.'),
    'Saturn': ('शनि यहाँ देरी और ज़िम्मेदारी लाता है: फल धीमा पर टिकाऊ, मेहनत ज़्यादा माँगता है।', 'Saturn here brings delay and duty: slow but lasting results, and it demands extra effort.'),
    'Rahu': ('राहु यहाँ अनोखी, विदेशी या अचानक बातें लाता है: बड़ी चाह, पर भ्रम और असंतोष भी।', 'Rahu here brings unusual, foreign or sudden elements: big ambition, but also confusion and dissatisfaction.'),
    'Ketu': ('केतु यहाँ विरक्ति लाता है: इस पक्ष में कुछ अधूरा या खोया-सा लगता है, पर गहरी समझ भी देता है।', 'Ketu here brings detachment: something in this area feels missing or lost, though it also gives depth.'),
}

# area-specific overrides: (area, planet) -> sentence (stronger and more exact than the generic one)
PLANET_AREA = {
    ('marriage', 'Saturn'): ('विवाह के स्थान में शनि: विवाह साथियों से देर से, या गंभीर/उम्र में बड़े साथी से। रिश्ता धीरे गर्म होता है पर टिकता है; ठंडापन और कर्तव्य-भाव शिकायत बन सकता है।', 'Saturn in the marriage area: marriage later than your peers, or to a serious or older partner. The bond warms slowly but lasts; coldness and duty can become the complaint.'),
    ('marriage', 'Mars'): ('विवाह के स्थान में मंगल: आकर्षण और जोश, पर गुस्से, ज़िद और बहस से टकराव। दोनों में से कोई एक हावी होना चाहता है।', 'Mars in the marriage area: attraction and passion, but clashes through anger, stubbornness and arguments. One of you wants to dominate.'),
    ('marriage', 'Rahu'): ('विवाह के स्थान में राहु: अलग पृष्ठभूमि, जाति, देश या असामान्य तरीके से रिश्ता। उम्मीदें बहुत ऊँची; गलतफहमी और भरोसे की परीक्षा होती है।', 'Rahu in the marriage area: a partner from a different background, community or country, or an unusual match. Expectations run very high; misunderstanding and trust get tested.'),
    ('marriage', 'Ketu'): ('विवाह के स्थान में केतु: रिश्ते में दूरी या उदासीनता, साथी आध्यात्मिक या अपने में खोया। साथ रहते हुए भी अकेलापन लग सकता है।', 'Ketu in the marriage area: distance or indifference in the relationship, a spiritual or withdrawn partner. You can feel alone even together.'),
    ('marriage', 'Sun'): ('विवाह के स्थान में सूर्य: साथी स्वाभिमानी और प्रभावशाली; अहं के टकराव मुख्य चुनौती।', 'The Sun in the marriage area: a proud, strong-willed partner; ego clashes are the main challenge.'),
    ('marriage', 'Moon'): ('विवाह के स्थान में चंद्र: भावुक, देखभाल करने वाला साथी; पर मूड बदलने से रिश्ते में उतार-चढ़ाव।', 'The Moon in the marriage area: an emotional, caring partner; mood changes bring ups and downs.'),
    ('marriage', 'Mercury'): ('विवाह के स्थान में बुध: साथी बुद्धिमान, बातूनी, दोस्त जैसा; बातें अधिक, गहराई कम हो सकती है।', 'Mercury in the marriage area: a clever, talkative, friend-like partner; lots of talk, sometimes less depth.'),
    ('marriage', 'Jupiter'): ('विवाह के स्थान में गुरु: समझदार, नैतिक साथी और विवाह पर रक्षा। बड़ी समस्याओं में भी रिश्ता संभल जाता है।', 'Jupiter in the marriage area: a wise, decent partner and protection over the marriage. Even big problems tend to get repaired.'),
    ('marriage', 'Venus'): ('विवाह के स्थान में शुक्र: आकर्षक साथी और प्रेम; पर दूसरों की ओर आकर्षण और भोग की परीक्षा भी।', 'Venus in the marriage area: an attractive partner and real romance; also temptation and indulgence to manage.'),
    ('career', 'Saturn'): ('करियर के स्थान में शनि: धीमी पर पक्की तरक्की, कड़ी मेहनत, बड़े संगठन या सरकार। 35-36 के बाद असली स्थिरता।', 'Saturn in the career area: slow but sure rise through hard work, big organisations or government. Real stability after about 35-36.'),
    ('career', 'Mars'): ('करियर के स्थान में मंगल: तकनीकी, इंजीनियरिंग, पुलिस/सेना, ज़मीन या खेल; तेज़ प्रगति, पर बॉस से टकराव।', 'Mars in the career area: technical, engineering, police/army, land or sport; fast progress, but clashes with bosses.'),
    ('career', 'Rahu'): ('करियर के स्थान में राहु: तकनीक, विदेश, मीडिया या असामान्य क्षेत्र में तेज़ उछाल; पर अचानक गिरावट और राजनीति का जोखिम।', 'Rahu in the career area: sudden rise in technology, foreign work, media or unusual fields; but risk of sudden falls and office politics.'),
    ('career', 'Ketu'): ('करियर के स्थान में केतु: काम में अरुचि या दिशा बार-बार बदलना; शोध, तकनीकी या आध्यात्मिक काम में अच्छा।', 'Ketu in the career area: losing interest in work or changing direction often; good in research, technical or spiritual work.'),
    ('career', 'Sun'): ('करियर के स्थान में सूर्य: अधिकार और पद की प्रबल इच्छा; सरकार, प्रशासन या नेतृत्व में सफलता।', 'The Sun in the career area: a strong wish for authority and position; success in government, administration or leadership.'),
    ('career', 'Jupiter'): ('करियर के स्थान में गुरु: सम्मानजनक काम, शिक्षा, कानून, वित्त या सलाह; प्रतिष्ठा अच्छी।', 'Jupiter in the career area: respectable work in education, law, finance or advice; a good reputation.'),
    ('career', 'Venus'): ('करियर के स्थान में शुक्र: कला, फ़ैशन, मनोरंजन, होटल, वित्त; आरामदायक काम-माहौल।', 'Venus in the career area: art, fashion, entertainment, hotels, finance; a comfortable workplace.'),
    ('career', 'Mercury'): ('करियर के स्थान में बुध: व्यापार, लेखा, लेखन, आईटी, संचार; कई काम साथ।', 'Mercury in the career area: business, accounts, writing, IT, communication; several jobs at once.'),
    ('career', 'Moon'): ('करियर के स्थान में चंद्र: जनता से जुड़ा काम; पर नौकरी और दिशा बदलती रहती है।', 'The Moon in the career area: work with the public; but jobs and direction keep changing.'),
    ('money', 'Saturn'): ('धन के स्थान में शनि: पैसा धीरे जुड़ता है, शुरुआती वर्ष तंगी के; परिवार से दूरी या कड़वी वाणी भी।', 'Saturn in the money area: money builds slowly, with tight early years; can also bring distance from family or harsh speech.'),
    ('money', 'Mars'): ('धन के स्थान में मंगल: कमाई साहस से, पर गुस्से और जल्दबाज़ी के खर्च; परिवार में बहस।', 'Mars in the money area: earning through boldness, but spending in anger and haste; arguments in the family.'),
    ('money', 'Rahu'): ('धन के स्थान में राहु: अचानक बड़ा पैसा आ सकता है और अचानक जा भी सकता है; गलत सलाह या धोखे से सावधान।', 'Rahu in the money area: big sudden money can come and go just as suddenly; beware of bad advice and fraud.'),
    ('money', 'Ketu'): ('धन के स्थान में केतु: बचत टिकती नहीं, पैसे के प्रति उदासीनता; परिवार से भावनात्मक दूरी।', 'Ketu in the money area: savings do not stay, indifference to money; emotional distance from family.'),
    ('money', 'Jupiter'): ('धन के स्थान में गुरु: अच्छी बचत, परिवार का सहारा और सम्मानजनक वाणी।', 'Jupiter in the money area: good savings, family support and respected speech.'),
    ('money', 'Venus'): ('धन के स्थान में शुक्र: सुख-सुविधा का धन, मीठी वाणी; खर्च विलासिता पर।', 'Venus in the money area: money for comforts and a pleasant way of speaking; spending on luxury.'),
    ('children', 'Saturn'): ('संतान के स्थान में शनि: संतान में देरी या कम संतान; बच्चों के साथ ज़िम्मेदारी अधिक, खुशी धीरे।', 'Saturn in the children area: delay in children or fewer children; more responsibility with them, joy that comes slowly.'),
    ('children', 'Rahu'): ('संतान के स्थान में राहु: संतान में देरी, चिकित्सा मदद की संभावना, या बच्चे बहुत अलग स्वभाव के।', 'Rahu in the children area: delay in children, a chance of needing medical help, or children of a very different nature.'),
    ('children', 'Ketu'): ('संतान के स्थान में केतु: संतान के विषय में चिंता या दूरी; पढ़ाई में भटकाव भी।', 'Ketu in the children area: worry or distance about children; distraction in studies too.'),
    ('children', 'Mars'): ('संतान के स्थान में मंगल: ऊर्जावान, ज़िद्दी संतान; गर्भ के समय अधिक सावधानी।', 'Mars in the children area: energetic, stubborn children; extra care during pregnancy.'),
    ('children', 'Jupiter'): ('संतान के स्थान में गुरु: संतान-सुख और बुद्धिमान बच्चे।', 'Jupiter in the children area: happiness through children and bright children.'),
    ('children', 'Sun'): ('संतान के स्थान में सूर्य: कम संतान, पर स्वाभिमानी और सफल।', 'The Sun in the children area: fewer children, but proud and successful ones.'),
    ('health', 'Saturn'): ('शरीर के स्थान में शनि: दुबलापन या थकान, जोड़ों और पुराने रोगों की प्रवृत्ति; उम्र के साथ अनुशासन ज़रूरी।', 'Saturn in the body area: thinness or tiredness, a tendency to joint and long-running problems; discipline becomes essential with age.'),
    ('health', 'Mars'): ('शरीर के स्थान में मंगल: ताकत और जोश, पर चोट, कटने, बुखार, सूजन और गुस्से से रक्तचाप का जोखिम।', 'Mars in the body area: strength and drive, but risk of injury, cuts, fever, inflammation and anger-driven blood pressure.'),
    ('health', 'Rahu'): ('शरीर के स्थान में राहु: बेचैनी, एलर्जी, अचानक या अस्पष्ट कारण वाले रोग; नशे की आदत से बचें।', 'Rahu in the body area: restlessness, allergies, sudden illness or illness with unclear cause; stay away from addictions.'),
    ('health', 'Ketu'): ('शरीर के स्थान में केतु: कमज़ोरी, अस्पष्ट लक्षण, चोट के निशान; शरीर की उपेक्षा न करें।', 'Ketu in the body area: weakness, unclear symptoms, scars; do not neglect the body.'),
    ('health', 'Sun'): ('शरीर के स्थान में सूर्य: जीवन-शक्ति अच्छी; पर गर्मी, सिरदर्द, आँख और रक्तचाप पर नज़र रखें।', 'The Sun in the body area: good vitality; watch heat, headaches, eyes and blood pressure.'),
    ('health', 'Moon'): ('शरीर के स्थान में चंद्र: स्वास्थ्य मन के साथ चलता है; सर्दी-ज़ुकाम, पानी का जमाव और भावनात्मक थकान।', 'The Moon in the body area: health follows the mind; colds, water retention and emotional exhaustion.'),
    ('health', 'Jupiter'): ('शरीर के स्थान में गुरु: अच्छी रोग-प्रतिरोधक शक्ति; पर उम्र के साथ वज़न, शुगर और यकृत पर ध्यान।', 'Jupiter in the body area: good resistance; with age watch weight, sugar and liver.'),
    ('property', 'Saturn'): ('घर के स्थान में शनि: घर-संपत्ति देर से, पुराना घर या घर से दूरी; माता के साथ गंभीर संबंध।', 'Saturn in the home area: property comes late, an old house or distance from home; a serious bond with mother.'),
    ('property', 'Mars'): ('घर के स्थान में मंगल: ज़मीन का योग अच्छा, पर संपत्ति-विवाद और घर में तनाव।', 'Mars in the home area: good for land, but property disputes and tension at home.'),
    ('property', 'Rahu'): ('घर के स्थान में राहु: घर बार-बार बदलना या विदेश में घर; घर में अशांति, कागज़ात में गड़बड़ी से सावधान।', 'Rahu in the home area: moving house often or a home abroad; unrest at home, beware of errors in property papers.'),
    ('property', 'Ketu'): ('घर के स्थान में केतु: जन्म-स्थान से दूरी, घर में मन न लगना।', 'Ketu in the home area: distance from the birthplace, not feeling settled at home.'),
    ('conflict', 'Saturn'): ('संघर्ष के स्थान में शनि: विरोधियों पर धीरे-धीरे जीत; लंबे केस भी अंत में आपके पक्ष में झुकते हैं।', 'Saturn in the struggle area: you beat opponents slowly; even long cases tend to lean your way in the end.'),
    ('conflict', 'Mars'): ('संघर्ष के स्थान में मंगल: प्रतियोगिता में जीत की ताकत; विरोधी टिक नहीं पाते।', 'Mars in the struggle area: the power to win competitions; opponents do not last.'),
    ('conflict', 'Rahu'): ('संघर्ष के स्थान में राहु: छिपे विरोधियों को हराने की क्षमता; पर कर्ज़ और नशे से सावधान।', 'Rahu in the struggle area: the ability to defeat hidden opponents; but be careful with debt and addictions.'),
    ('conflict', 'Jupiter'): ('संघर्ष के स्थान में गुरु: दूसरों की सेवा अच्छी, पर अपने ही लोग विरोध कर सकते हैं; कर्ज़ लेने में उदारता नुकसान देती है।', 'Jupiter in the struggle area: good at serving others, but your own people can oppose you; being casual with loans hurts.'),
    ('conflict', 'Venus'): ('संघर्ष के स्थान में शुक्र: सुख-सुविधा के लिए कर्ज़; रिश्तों में विरोध।', 'Venus in the struggle area: loans taken for comforts; opposition within relationships.'),
    ('conflict', 'Moon'): ('संघर्ष के स्थान में चंद्र: चिंता और पेट की समस्याएँ; मन दूसरों की बातों से जल्दी आहत।', 'The Moon in the struggle area: worry and stomach trouble; the mind gets hurt easily by others.'),
    ('foreign', 'Rahu'): ('विदेश के स्थान में राहु: विदेश जाने या विदेश से जुड़ने का प्रबल योग; खर्च और नींद की समस्या भी।', 'Rahu in the foreign area: a strong pull to go abroad or work with foreign links; also expense and sleep trouble.'),
    ('foreign', 'Saturn'): ('विदेश के स्थान में शनि: दूर जगह पर लंबा संघर्ष-भरा रहना; अकेलापन और खर्च।', 'Saturn in the foreign area: long, effortful stays far away; loneliness and expense.'),
    ('foreign', 'Ketu'): ('विदेश के स्थान में केतु: आध्यात्मिक यात्राएँ, मोक्ष की ओर झुकाव; खर्च पर नियंत्रण कम।', 'Ketu in the foreign area: spiritual journeys, a pull towards letting go; little control over expenses.'),
    ('father', 'Sun'): ('पिता के स्थान में सूर्य: प्रभावशाली पिता, पर अहं के टकराव।', 'The Sun in the father area: an influential father, but ego clashes.'),
    ('father', 'Saturn'): ('पिता के स्थान में शनि: पिता से दूरी, कठोर अनुशासन या पिता के जीवन में संघर्ष; भाग्य देर से जागता है।', 'Saturn in the father area: distance from father, strict discipline or struggle in his life; luck wakes up late.'),
    ('father', 'Rahu'): ('पिता के स्थान में राहु: पिता से विचार नहीं मिलते, परंपरा से हटकर सोच; भाग्य में उतार-चढ़ाव।', 'Rahu in the father area: you and your father think differently; you break from tradition; luck goes up and down.'),
    ('father', 'Ketu'): ('पिता के स्थान में केतु: पिता से भावनात्मक दूरी; आध्यात्मिक झुकाव।', 'Ketu in the father area: emotional distance from father; a spiritual leaning.'),
    ('mother', 'Saturn'): ('माता के स्थान में शनि: माता के जीवन में कठिनाई या उनसे दूरी; बचपन में सुख कम।', 'Saturn in the mother area: hardship in your mother’s life or distance from her; less comfort in childhood.'),
    ('mother', 'Mars'): ('माता के स्थान में मंगल: माता से बहस, घर में तनाव।', 'Mars in the mother area: arguments with mother, tension at home.'),
    ('mother', 'Rahu'): ('माता के स्थान में राहु: माता के स्वास्थ्य या संबंध में उलझन।', 'Rahu in the mother area: complications in your mother’s health or your bond with her.'),
    ('mother', 'Ketu'): ('माता के स्थान में केतु: माता से भावनात्मक दूरी।', 'Ketu in the mother area: emotional distance from mother.'),
    ('mother', 'Moon'): ('माता के स्थान में चंद्र: माता से गहरा लगाव और उनका सहारा।', 'The Moon in the mother area: a deep bond with mother and her support.'),
    ('mother', 'Jupiter'): ('माता के स्थान में गुरु: माता का आशीर्वाद, सुखी घर।', 'Jupiter in the mother area: your mother’s blessing and a happy home.'),
}

# aspects on the main house of an area
# Each entry has three wordings of the same reading. A report uses them in turn, so a planet that looks at several
# areas is not described in the same sentence each time (see pick()).
ASPECT_ON = {
    'Jupiter': [('गुरु की दृष्टि इस पक्ष पर है: बड़ी गड़बड़ी को संभालने वाली रक्षा।', 'Jupiter looks at this area: a protection that repairs big damage.'),
                ('यहाँ गुरु की नज़र भी है, इसलिए बात बिगड़ने लगे तो कोई सहारा या सही सलाह समय पर मिल जाती है।', 'Jupiter also watches over this area, so when things start to go wrong, help or good advice tends to arrive in time.'),
                ('गुरु की दृष्टि यहाँ बचाव का काम करती है: नुकसान होता भी है तो पूरा नहीं होता।', 'Jupiter’s gaze here acts as a safeguard: even when there is a loss, it is rarely a complete one.')],
    'Saturn': [('शनि की दृष्टि इस पक्ष पर है: देरी और बोझ, पर समय के साथ परिपक्वता।', 'Saturn looks at this area: delay and burden, but maturity with time.'),
               ('शनि भी यहाँ देखता है: परिणाम धीरे आता है, पर जो बनता है वह टिकता है।', 'Saturn watches this area too: results come slowly, but what gets built here lasts.'),
               ('इस पक्ष पर शनि की नज़र ज़िम्मेदारी बढ़ाती है; जल्दी की उम्मीद न रखें, लगातार काम करें।', 'Saturn’s gaze adds responsibility here; do not expect quick results, keep working steadily.')],
    'Mars': [('मंगल की दृष्टि इस पक्ष पर है: तनाव, बहस या जल्दबाज़ी की प्रवृत्ति।', 'Mars looks at this area: a tendency to tension, arguments or haste.'),
             ('मंगल की नज़र यहाँ गर्मी लाती है: फैसले जल्दी में न लें और कड़वी बात से बचें।', 'Mars’s gaze brings heat here: avoid deciding in a hurry and avoid harsh words.'),
             ('यहाँ मंगल भी देखता है: ऊर्जा बहुत है, पर गुस्से या झगड़े में वह बेकार जा सकती है।', 'Mars watches this area too: there is plenty of energy, but it can be wasted in anger or quarrels.')],
}

KARAKA = {
    'strong': [('इस पक्ष का स्वाभाविक ग्रह {p} आपकी कुंडली में बलवान है: बुनियाद मज़बूत।', 'The natural planet of this area, {p}, is strong in your chart: the foundation is solid.'),
               ('{p}, जो इस विषय का स्वाभाविक ग्रह है, आपकी कुंडली में अच्छी स्थिति में है, इसलिए यहाँ सहारा बना रहता है।', '{p}, the planet that naturally looks after this subject, is well placed in your chart, so support stays in place here.'),
               ('इस विषय के स्वाभाविक ग्रह {p} का बल आपके साथ है: कठिन समय में भी यह पक्ष जल्दी संभलता है।', 'The strength of {p}, the natural planet of this subject, is on your side: even in hard times this area recovers quickly.')],
    'weak': [('इस पक्ष का स्वाभाविक ग्रह {p} आपकी कुंडली में कमज़ोर है: यहाँ अपने-आप कुछ नहीं मिलेगा, मेहनत और धैर्य लगेगा।', 'The natural planet of this area, {p}, is weak in your chart: nothing here comes by itself; it takes effort and patience.'),
             ('{p}, जो इस विषय का स्वाभाविक ग्रह है, आपकी कुंडली में कम बल रखता है, इसलिए यहाँ लगातार प्रयास से ही नतीजा आता है।', '{p}, the planet that naturally looks after this subject, has little strength in your chart, so results here come through steady effort.')],
}

# verdict per level (area-neutral wording)
LEVELS = ['hard', 'weak', 'mixed', 'strong', 'very strong']
LEVEL = {
    'very strong': ('बहुत मज़बूत', 'Very strong'), 'strong': ('मज़बूत', 'Strong'), 'mixed': ('मिला-जुला', 'Mixed'),
    'weak': ('कमज़ोर', 'Weak'), 'hard': ('कठिन', 'Hard'),
}
VERDICT = {
    'very strong': ('यह आपकी कुंडली के सबसे अच्छे पक्षों में से है। यहाँ के अवसर पकड़ें; यही आपको आगे ले जाएगा।', 'This is one of the best parts of your chart. Take the chances here; this is what will carry you forward.'),
    'strong': [('यह पक्ष अच्छा है। रुकावटें आएँगी, पर कुल मिलाकर परिणाम आपके पक्ष में है।', 'This area is good. There will be hurdles, but overall the result goes your way.'),
               ('यहाँ कुंडली साथ देती है। छोटी अड़चनें आती हैं, पर अंत में बात बन जाती है।', 'The chart supports you here. Small hitches come up, but in the end things work out.'),
               ('यह आपका मज़बूत पक्ष है: मेहनत का फल यहाँ दूसरे पक्षों से जल्दी मिलता है।', 'This is one of your stronger areas: effort pays off here sooner than elsewhere.')],
    'mixed': [('यह पक्ष मिला-जुला है: कुछ बातें साथ देती हैं, कुछ रोकती हैं। परिणाम आपके फैसलों और समय पर अधिक निर्भर है।', 'This area is mixed: some things help, some hold you back. The result depends more on your choices and timing.'),
              ('यहाँ अच्छे और कठिन, दोनों संकेत हैं। सही समय चुनें तो परिणाम अच्छा रहता है।', 'There are both good and difficult signs here. Pick the right timing and the result is good.'),
              ('यह पक्ष न बहुत आसान है, न बहुत कठिन: आप कैसे और कब कदम उठाते हैं, उसी से फ़र्क पड़ता है।', 'This area is neither easy nor very hard: how and when you act is what makes the difference.')],
    'weak': ('यह पक्ष आपकी कुंडली में दूसरों से अधिक देखभाल माँगता है। यहाँ नतीजे अधिक मेहनत और धैर्य से आते हैं, और सही समय चुनने से बहुत फ़र्क पड़ता है।', 'This area needs more care than most in your chart. Results here come with more effort and patience, and choosing the right time makes a real difference.'),
    'hard': ('यह आपकी कुंडली के कठिन पक्षों में से है, और यहाँ जो संघर्ष आप महसूस करते हैं, वह कल्पना नहीं है। सही समय, अच्छी सलाह और लगातार प्रयास से यहाँ साफ़ फ़र्क आता है।', 'This is one of the harder parts of your chart, and the struggle you feel here is real. Good timing, sound advice and steady effort make a clear difference here.'),
}

# practical advice per area: (do, avoid) for good and difficult cases
ADVICE = {
    'self': (('रोज़ की दिनचर्या तय करें; सुबह जल्दी उठें; अपने निर्णय लिखकर लें।', 'Fix a daily routine; wake early; write down your decisions before making them.'),
             ('दूसरों की राय पर अपनी दिशा न बदलें; गुस्से में बड़ा फैसला न लें।', 'Do not change direction on other people’s opinions; never make big decisions in anger.')),
    'mind': (('नींद पूरी करें, रोज़ 20 मिनट टहलें, किसी एक भरोसेमंद व्यक्ति से मन की बात कहें। लंबे समय तक उदासी रहे तो डॉक्टर या परामर्शदाता से मिलें।', 'Sleep fully, walk 20 minutes a day, and talk to one trusted person. If low mood lasts for weeks, see a doctor or counsellor.'),
             ('रात देर तक सोचते रहना, नशा, अकेले में घुटना, और हर बात का सबसे बुरा अर्थ निकालना।', 'Late-night overthinking, alcohol or drugs, bottling things up alone, and reading the worst into everything.')),
    'money': (('हर महीने आय का एक तय हिस्सा पहले बचाएँ; कर्ज़ हो तो सबसे महँगा कर्ज़ पहले चुकाएँ; लिखित हिसाब रखें।', 'Save a fixed share of income first every month; if in debt, clear the most expensive loan first; keep written accounts.'),
              ('सट्टा, जल्दी अमीर बनाने वाली योजनाएँ, बिना लिखा-पढ़ी उधार देना, और किसी की ज़मानत लेना।', 'Speculation, get-rich-quick schemes, lending without paperwork, and standing guarantee for anyone’s loan.')),
    'career': (('एक क्षेत्र में गहरी कुशलता बनाएँ; अच्छे समय में नौकरी बदलने या प्रमोशन के लिए आवेदन करें; संपर्क बनाए रखें।', 'Build deep skill in one field; apply for a change or promotion in a good period; keep your contacts warm.'),
               ('कठिन समय में गुस्से में इस्तीफ़ा, बॉस से खुला टकराव, और बिना योजना के व्यवसाय शुरू करना।', 'Resigning in anger during a hard period, open fights with bosses, and starting a business with no plan.')),
    'education': (('एक विषय चुनकर टिके रहें; छोटे लक्ष्य और रोज़ का अभ्यास; अच्छे शिक्षक से मार्गदर्शन।', 'Choose one subject and stay with it; small goals and daily practice; guidance from a good teacher.'),
                  ('बार-बार विषय बदलना, आखिरी समय की पढ़ाई, गलत संगत।', 'Switching subjects again and again, last-minute study, bad company.')),
    'marriage': (('साफ़ बात करें, उम्मीदें शुरू में ही तय करें; विवाह से पहले स्वभाव, परिवार और आर्थिक स्थिति ठीक से जानें; झगड़े के बाद उसी दिन बात सुलझाएँ।', 'Talk plainly and agree expectations early; before marriage, really learn the person’s nature, family and finances; settle a quarrel the same day.'),
                 ('जल्दबाज़ी में रिश्ता, तीसरे व्यक्ति को झगड़े में लाना, ताने और चुप्पी की सज़ा।', 'Rushing into a relationship, bringing a third person into fights, taunts and the silent treatment.')),
    'children': (('समय पर चिकित्सा जाँच; बच्चों के साथ रोज़ का समय; उनकी रुचि पहचानें।', 'Timely medical check-ups; daily time with your children; notice what they are drawn to.'),
                 ('बच्चों पर अपनी अधूरी इच्छाएँ थोपना; संतान में देरी हो तो केवल उपायों पर निर्भर रहना।', 'Pushing your unfinished dreams onto children; relying only on rituals if children are delayed.')),
    'father': (('पिता से सम्मान से बात करें; उनके स्वास्थ्य और कागज़ात पर ध्यान रखें।', 'Speak with your father respectfully; keep an eye on his health and paperwork.'),
               ('अहं में संवाद बंद करना।', 'Shutting down communication out of ego.')),
    'mother': (('माता के साथ समय बिताएँ, उनके स्वास्थ्य की नियमित जाँच कराएँ।', 'Spend time with your mother and get her health checked regularly.'),
               ('घर की बातों को बाहर ले जाना।', 'Taking home matters outside the family.')),
    'siblings': (('भाई-बहन के साथ संपत्ति और पैसे की बातें लिखित में रखें।', 'Keep property and money matters with siblings in writing.'),
                 ('पुरानी शिकायतों को बढ़ाना।', 'Feeding old grievances.')),
    'health': (('साल में एक बार पूरी जाँच; ऊपर बताए शरीर के हिस्सों पर विशेष ध्यान; वज़न और नींद नियमित।', 'A full check-up once a year; special attention to the body areas listed above; regular weight and sleep.'),
               ('लक्षणों को टालना, खुद दवा लेना, और केवल ज्योतिषीय उपाय पर भरोसा करना। यह रिपोर्ट रोग नहीं बताती; डॉक्टर ही बताएँगे।', 'Ignoring symptoms, self-medicating, and relying only on astrological remedies. This report does not diagnose; only a doctor can.')),
    'conflict': (('हर लेन-देन लिखित रखें; केस में अच्छा वकील और धैर्य; कर्ज़ की सूची बनाकर एक-एक चुकाएँ।', 'Keep every deal in writing; in a case, a good lawyer and patience; list your debts and repay one by one.'),
                 ('गुस्से में मुकदमा, नया कर्ज़ लेकर पुराना चुकाना, और किसी की ज़मानत।', 'Suing in anger, taking new loans to pay old ones, and standing guarantee.')),
    'property': (('कागज़ात की पूरी जाँच, वकील से सलाह; अच्छे समय में ही सौदा।', 'Check all papers fully and take legal advice; sign only in a good period.'),
                 ('विवादित ज़मीन, बिना रजिस्ट्री का सौदा, कर्ज़ लेकर दिखावे का घर।', 'Disputed land, deals without registration, a showy house bought on heavy loans.')),
    'foreign': (('वीज़ा और नौकरी के कागज़ पक्के करें; अच्छे समय में आवेदन; वहाँ के खर्च का हिसाब पहले।', 'Make visa and job papers watertight; apply in a good period; work out the cost of living first.'),
                ('एजेंटों पर आँख मूँदकर भरोसा, बिना नौकरी के जाना।', 'Trusting agents blindly, going without a confirmed job.')),
    'friends': (('कुछ भरोसेमंद लोगों का नेटवर्क बनाएँ; अच्छे समय में अपने लक्ष्य लोगों को बताएँ।', 'Build a network of a few reliable people; share your goals with them in good periods.'),
                ('दोस्ती में पैसे का लेन-देन।', 'Mixing friendship with lending money.')),
    'spirit': (('रोज़ थोड़ा मौन, प्रार्थना या ध्यान; किसी सच्चे गुरु या ग्रंथ से जुड़ें।', 'A little silence, prayer or meditation each day; connect with a genuine teacher or text.'),
               ('डर बेचने वाले लोगों और महँगे "उपायों" से दूर रहें।', 'Stay away from people selling fear and expensive "remedies".')),
}

# what each planet's period brings (plain)
PERIOD_THEME = {
    'Sun': ('पद, अधिकार, सरकार, पिता और आत्मविश्वास की बातें आगे आती हैं; अहं के टकराव भी।', 'matters of position, authority, government, father and confidence come forward; so do ego clashes.'),
    'Moon': ('मन, माता, घर, जनता और भावनाएँ केंद्र में; मन के उतार-चढ़ाव अधिक।', 'mind, mother, home, the public and feelings take centre stage; more mood swings.'),
    'Mars': ('ऊर्जा, साहस, ज़मीन, भाई-बहन और प्रतियोगिता; गुस्सा, चोट और विवाद का जोखिम।', 'energy, courage, land, siblings and competition; risk of anger, injury and disputes.'),
    'Mercury': ('पढ़ाई, व्यापार, बातचीत, लेखन और नए संपर्क; बेचैनी और ज़्यादा सोचना।', 'study, business, communication, writing and new contacts; restlessness and overthinking.'),
    'Jupiter': ('विकास, ज्ञान, विवाह, संतान, गुरु, धन और ज़िम्मेदारी के बड़े फैसले।', 'growth, knowledge, marriage, children, teachers, money and big decisions about duty.'),
    'Venus': ('प्रेम, विवाह, सुख-सुविधा, वाहन, कला और धन; भोग और खर्च भी।', 'love, marriage, comforts, vehicles, art and money; also indulgence and spending.'),
    'Saturn': ('मेहनत, ज़िम्मेदारी, देरी, धैर्य और कर्म का हिसाब।', 'hard work, duty, delay, patience and the payback of past actions.'),
    'Rahu': ('बड़ी इच्छाएँ, अचानक बदलाव, विदेश, तकनीक; भ्रम, बेचैनी और गलत लोगों का जोखिम।', 'big ambition, sudden change, foreign links, technology; confusion, restlessness and the risk of wrong people.'),
    'Ketu': ('विरक्ति, अचानक अंत, आध्यात्म और भीतर की खोज; किसी चीज़ से मोह टूटना।', 'detachment, sudden endings, spirituality and inner search; losing attachment to something.'),
}
TONE = {
    'good': ('अनुकूल', 'Favourable'), 'mixed': ('मिला-जुला', 'Mixed'), 'hard': ('कठिन', 'Difficult'),
}

HARD_LEVEL = {
    0: ('हल्का', 'Light'), 1: ('असली', 'Real'), 2: ('भारी', 'Heavy'),
}
HARD_TEXT = {
    0: ('इस समय कुंडली में कोई बड़ा कठिन दौर नहीं चल रहा। जो परेशानी है, वह मुख्यतः सामान्य जीवन की है और आपके फैसलों से सुधर सकती है।', 'No major hard period is running in your chart right now. The trouble you feel is mostly ordinary life and can improve through your decisions.'),
    1: ('इस समय एक असली कठिन दौर चल रहा है। जो दबाव आप महसूस करते हैं, वह कुंडली में दिखता है। यह स्थायी नहीं है: नीचे दी तारीख तक यह बना रहेगा, उसके बाद हल्का होगा।', 'A real hard period is running now. The pressure you feel is shown in the chart. It is not permanent: it lasts until the date below, then eases.'),
    2: ('इस समय एक भारी दौर चल रहा है: कई कठिन कारक एक साथ सक्रिय हैं। यह आपकी कमज़ोरी नहीं, समय का दबाव है। इस दौर में बचाव पहले, बड़े जोखिम बाद में; नीचे दी तारीख तक धैर्य रखें।', 'A heavy period is running now: several hard factors are active at once. This is not your weakness; it is the pressure of the time. In this phase protect first and take big risks later; hold on until the date below.'),
}

MONTH_GRADE = {
    'strong': ('अच्छा', 'Good'), 'average': ('सामान्य', 'Average'), 'weak': ('सावधानी', 'Careful'),
}
MONTH_TIP = {
    'strong': [('आवेदन, मुलाकात, नई शुरुआत और ज़रूरी बातचीत के लिए अच्छा महीना।', 'Good month for applications, meetings, new starts and important conversations.'),
               ('जो काम टाल रहे थे, उसे इस महीने शुरू करें; लोग आपकी बात सुनेंगे।', 'Start what you have been putting off this month; people will listen to you.'),
               ('आगे बढ़ने का महीना: प्रस्ताव भेजें, ज़रूरी लोगों से मिलें।', 'A month to move forward: send the proposal, meet the people who matter.')],
    'average': [('नियमित काम जारी रखें; बड़े फैसले तैयारी के साथ।', 'Keep up the regular work; big decisions only with preparation.'),
                ('सामान्य महीना: रोज़ के काम पर ध्यान दें, नई बड़ी ज़िम्मेदारी सोच-समझकर लें।', 'An ordinary month: focus on daily work and take on anything big only after thinking it through.'),
                ('इस महीने अधूरे काम पूरे करें; नई शुरुआत अगले अच्छे महीने तक रोक सकते हैं।', 'Use this month to finish pending work; new starts can wait for the next good month.'),
                ('स्थिर महीना: खर्च और समय की योजना बनाएँ, जल्दबाज़ी के फैसलों से बचें।', 'A steady month: plan your spending and time, and avoid rushed decisions.')],
    'weak': [('बड़े पैसे, नई साझेदारी और विवाद से बचें; स्वास्थ्य और नींद पर ध्यान।', 'Avoid big money moves, new partnerships and disputes; look after health and sleep.'),
             ('सावधानी का महीना: कागज़ ध्यान से पढ़ें, उधार न दें, आराम पूरा लें।', 'A month for care: read papers carefully, do not lend money, and get enough rest.'),
             ('इस महीने बहस और बड़े खर्च टालें; शरीर की छोटी शिकायतों को नज़रअंदाज़ न करें।', 'Put off arguments and big expenses this month; do not ignore small health complaints.')],
}

REMEDY = {
    'Sun': ('सुबह उगते सूर्य को जल दें, पिता और बड़ों का सम्मान करें, रविवार को गेहूँ या गुड़ का दान।', 'Offer water to the rising Sun, respect your father and elders, give wheat or jaggery on Sundays.'),
    'Moon': ('सोमवार को दूध या चावल का दान, माता की सेवा, रात को देर तक मोबाइल नहीं।', 'Give milk or rice on Mondays, care for your mother, no phone late at night.'),
    'Mars': ('मंगलवार को हनुमान चालीसा, गुस्से में चुप रहने का नियम, नियमित व्यायाम।', 'Hanuman Chalisa on Tuesdays, a rule of silence when angry, regular exercise.'),
    'Mercury': ('बुधवार को हरी सब्ज़ी या मूँग का दान, रोज़ कुछ पढ़ना-लिखना, वचन निभाना।', 'Give green vegetables or moong on Wednesdays, read or write daily, keep your word.'),
    'Jupiter': ('गुरुवार को पीली दाल या हल्दी का दान, शिक्षक और बड़ों का आदर, किसी को पढ़ाना।', 'Give yellow lentils or turmeric on Thursdays, honour teachers and elders, teach someone.'),
    'Venus': ('शुक्रवार को सफ़ेद मिठाई या चावल का दान, घर साफ़ और सुंदर रखें, जीवनसाथी का सम्मान।', 'Give white sweets or rice on Fridays, keep the home clean and pleasant, respect your partner.'),
    'Saturn': ('शनिवार को सरसों तेल या काले तिल का दान, मज़दूरों और बुज़ुर्गों की मदद, अनुशासन।', 'Give mustard oil or black sesame on Saturdays, help workers and the elderly, keep discipline.'),
    'Rahu': ('शनिवार को कंबल या नारियल का दान, नशे से पूरी दूरी, अपने फैसले सोच-समझकर।', 'Give a blanket or coconut on Saturdays, stay completely away from intoxicants, think decisions through.'),
    'Ketu': ('कुत्तों को भोजन, गणेश जी की पूजा, अधूरे काम पूरे करना।', 'Feed dogs, pray to Ganesha, finish unfinished work.'),
}

BODY = {   # house -> body area (classical Kalapurusha mapping), plain
    1: ('सिर और चेहरा', 'head and face'), 2: ('मुँह, दाँत, गला', 'mouth, teeth, throat'), 3: ('कंधे, बाँहें, साँस', 'shoulders, arms, breathing'),
    4: ('छाती और हृदय', 'chest and heart'), 5: ('पेट का ऊपरी भाग', 'upper stomach'), 6: ('आँतें और पाचन', 'intestines and digestion'),
    7: ('कमर का निचला हिस्सा, गुर्दे', 'lower back and kidneys'), 8: ('गुप्त अंग और मलत्याग', 'private parts and elimination'),
    9: ('कूल्हे और जाँघें', 'hips and thighs'), 10: ('घुटने और जोड़', 'knees and joints'), 11: ('पिंडलियाँ, टखने', 'calves and ankles'),
    12: ('पैर, नींद, आँखें', 'feet, sleep and eyes'),
}

MONTH_LORD = {   # the planet ruling a month of the birthday-year: what it colours
    'Sun': ('सरकारी काम, पद, पिता', 'official work, position, father'), 'Moon': ('घर, माता, मन', 'home, mother, mood'),
    'Mars': ('ज़मीन, साहस, बहस से बचें', 'land, courage; avoid quarrels'), 'Mercury': ('पढ़ाई, कागज़, व्यापार', 'study, papers, trade'),
    'Jupiter': ('सलाह, धन, शुभ कार्य', 'advice, money, auspicious events'), 'Venus': ('रिश्ते, सुख, खरीदारी', 'relationships, comforts, purchases'),
    'Saturn': ('मेहनत, देरी, धैर्य', 'hard work, delay, patience'), 'Rahu': ('अचानक बदलाव, विदेश, सावधानी', 'sudden change, foreign links, caution'),
    'Ketu': ('भीतर की शांति, अधूरे काम निपटाएँ', 'inner calm; finish loose ends'),
}

# direct answers to the Life Book questions: area -> (good, mixed, bad), each (hi, en)
ANSWER = {
    'money': (('हाँ। धन आपकी कुंडली का मज़बूत पक्ष है; तंगी स्थायी नहीं, सही आदतों से धन टिकेगा।', 'Yes. Money is a strong part of your chart; tight times are not permanent, and with the right habits money will stay.'),
              ('धीरे-धीरे। धन आएगा, पर अपने-आप नहीं टिकेगा; बचत और कर्ज़ पर अनुशासन ही फर्क लाएगा।', 'Slowly. Money will come, but it will not stay by itself; discipline with saving and debt is what makes the difference.'),
              ('यह आसान नहीं होगा। धन में बार-बार की रुकावट कुंडली में दिखती है; कठोर बजट, कर्ज़ से दूरी और अच्छे समय का उपयोग ही रास्ता है।', 'It will not be easy. Repeated money obstacles show in the chart; a strict budget, staying out of debt and using the good periods is the way through.')),
    'career': (('करियर आपकी ताकत है। सही समय पर बड़े कदम उठाएँ, उन्नति कुंडली में है।', 'Career is your strength. Take big steps in the right periods; progress is in the chart.'),
               ('करियर में प्रगति है, पर सीधी रेखा में नहीं: उतार-चढ़ाव और बदलाव के साथ।', 'There is progress in career, but not in a straight line: with ups, downs and changes.'),
               ('करियर में संघर्ष अधिक है: देर से स्थिरता, बदलाव और दबाव। एक कौशल में गहराई और धैर्य ही सबसे बड़ा सहारा है।', 'Career holds more struggle: stability comes late, with changes and pressure. Depth in one skill and patience are your best support.')),
    'marriage': (('विवाह और रिश्ता आपका सहारा बनेगा; सही साथी के साथ यह जीवन का अच्छा पक्ष है।', 'Marriage and partnership will be a support; with the right partner this is a good part of life.'),
                 ('रिश्ता बनेगा और चलेगा, पर उसमें मेहनत लगेगी: देरी, मतभेद या दूरी के दौर आएँगे।', 'A relationship will form and last, but it needs work: there will be phases of delay, disagreement or distance.'),
                 ('विवाह आपकी कुंडली का कठिन पक्ष है: देरी, तनाव या टूटन का जोखिम सच्चा है। जल्दबाज़ी न करें, साथी का स्वभाव ठीक से परखें, और झगड़ों को बढ़ने न दें।', 'Marriage is a hard part of your chart: the risk of delay, strain or breakdown is real. Do not rush, judge the partner’s nature carefully, and do not let quarrels grow.')),
    'health': (('मूल स्वास्थ्य अच्छा है; नियमित दिनचर्या से यह बना रहेगा।', 'Basic health is good; a regular routine will keep it that way.'),
               ('स्वास्थ्य सामान्य है, पर कुछ कमज़ोर हिस्से हैं जिन पर नियमित ध्यान चाहिए।', 'Health is average, with some weak spots that need regular attention.'),
               ('स्वास्थ्य पर आपको दूसरों से अधिक ध्यान देना होगा। लक्षणों को टालना यहाँ महँगा पड़ता है; नियमित जाँच ज़रूरी है।', 'You need to look after your health more than most people. Ignoring symptoms costs you more; regular check-ups are essential.')),
    'mind': (('मन मूल रूप से मज़बूत है; बेचैनी के दौर आते हैं पर टिकते नहीं।', 'Your mind is basically strong; restless phases come but do not stay.'),
             ('मन में उतार-चढ़ाव रहेगा; शांति आदतों से आएगी: नींद, दिनचर्या और बात करने वाला कोई।', 'The mind will have ups and downs; peace comes from habits: sleep, routine and someone to talk to.'),
             ('मन पर भार आपकी कुंडली में साफ़ है: चिंता, उदासी या बेचैनी लंबे समय तक रह सकती है। यह कमज़ोरी नहीं; इसे गंभीरता से लें, और ज़रूरत हो तो डॉक्टर या परामर्शदाता से मिलें।', 'A weight on the mind is clear in your chart: worry, low mood or restlessness can last long. It is not weakness; take it seriously, and see a doctor or counsellor if needed.')),
    'conflict': (('विरोधियों और कर्ज़ पर आप भारी पड़ते हैं; लड़ाई लंबी हो सकती है पर अंत आपके पक्ष में झुकता है।', 'You get the better of opponents and debt; the fight may be long but the end leans your way.'),
                 ('विवाद और कर्ज़ संभल सकते हैं, पर समझौता और कागज़ी सावधानी ज़रूरी है।', 'Disputes and debt can be handled, but you need compromise and careful paperwork.'),
                 ('विरोध, केस या कर्ज़ आपको भारी पड़ सकते हैं। नए झगड़े और नया कर्ज़ टालें; जो चल रहा है उसे अच्छे वकील और धैर्य से निपटाएँ।', 'Opponents, cases or debt can weigh heavily on you. Avoid new fights and new loans; settle what is running with a good lawyer and patience.')),
    'children': (('संतान का सुख कुंडली में अच्छा है।', 'Happiness through children is good in the chart.'),
                 ('संतान होगी, पर देरी, चिंता या ज़िम्मेदारी के दौर के साथ।', 'Children are shown, but with phases of delay, worry or heavy responsibility.'),
                 ('संतान के विषय में कुंडली कठिनाई दिखाती है: देरी या चिकित्सा मदद की ज़रूरत संभव है। समय पर डॉक्टर से मिलें; केवल उपायों पर न रुकें।', 'The chart shows difficulty about children: delay or the need for medical help is possible. See a doctor in time; do not rely on rituals alone.')),
    'property': (('हाँ, अपना घर या ज़मीन होने का योग अच्छा है।', 'Yes, owning a home or land is well shown.'),
                 ('संपत्ति होगी, पर देर से या कर्ज़ और मेहनत के साथ।', 'Property will come, but late, or with loans and effort.'),
                 ('संपत्ति में देरी, विवाद या कागज़ी समस्या का जोखिम है। हर सौदा पूरी जाँच के बाद ही करें।', 'Property carries a risk of delay, disputes or paperwork trouble. Close any deal only after a full check.')),
    'foreign': (('हाँ, विदेश से जुड़ने या दूर बसने का योग स्पष्ट है।', 'Yes, foreign links or settling far away are clearly shown.'),
                ('विदेश यात्रा संभव है; बसना इस पर निर्भर है कि सही समय पर प्रयास करें।', 'Foreign travel is possible; settling depends on trying in the right period.'),
                ('विदेश में बसने का योग कमज़ोर है; जाएँ तो पक्की नौकरी और कागज़ों के साथ ही।', 'Settling abroad is weakly shown; if you go, go only with a confirmed job and papers.')),
    'education': (('पढ़ाई और कौशल आपकी ताकत है; आगे की पढ़ाई या प्रमाणपत्र लाभ देगा।', 'Learning is your strength; further study or a certificate will pay off.'),
                  ('पढ़ाई में प्रगति मेहनत से है; बीच में रुकावट या विषय बदलना संभव।', 'Study progresses through effort; breaks or a change of subject are possible.'),
                  ('पढ़ाई में रुकावटें कुंडली में दिखती हैं; व्यावहारिक कौशल पर ज़ोर अधिक लाभ देगा।', 'The chart shows obstacles in formal study; practical skills will pay you more.')),
}

MOON_SIGN = [   # emotional nature by Moon sign (plain)
    ('भावनाएँ तेज़ और सीधी: जल्दी गुस्सा, जल्दी शांत। इंतज़ार करना कठिन लगता है।', 'Feelings are quick and direct: fast to anger, fast to cool. Waiting is hard for you.'),
    ('मन स्थिर और सुख चाहने वाला: सुरक्षा, अच्छा भोजन और अपने लोग मन को शांत रखते हैं। बदलाव से असहज।', 'A steady mind that seeks comfort: security, good food and your own people keep you calm. Change unsettles you.'),
    ('मन जिज्ञासु और बेचैन: बात करके हल्का होता है, एक साथ कई विचार। ज़्यादा सोचने की आदत।', 'A curious, restless mind: talking lightens it; many thoughts at once. A habit of overthinking.'),
    ('मन बहुत भावुक और परिवार से जुड़ा: माँ और घर मन की जड़ हैं। चोट जल्दी लगती है, देर से भरती है।', 'A very emotional mind tied to family: mother and home are its roots. Hurt comes fast and heals slowly.'),
    ('मन को सम्मान और पहचान चाहिए: उदार, गर्वीला; अनदेखी से आहत।', 'The mind needs respect and recognition: generous, proud; hurt by being ignored.'),
    ('मन व्यवस्था और सुधार चाहता है: चिंता और आलोचना की आदत, विशेषकर अपनी ही।', 'The mind wants order and improvement: a habit of worry and criticism, especially of yourself.'),
    ('मन को संतुलन और साथ चाहिए: अकेले निर्णय लेना कठिन, झगड़े से बचना।', 'The mind needs balance and company: deciding alone is hard; you avoid conflict.'),
    ('मन गहरा और तीव्र: भरोसा देर से, भूलना कठिन। भीतर बहुत कुछ छिपा रहता है।', 'A deep, intense mind: slow to trust, slow to forget. Much stays hidden inside.'),
    ('मन आशावादी और स्वतंत्र: आदर्श और विश्वास मन को ऊपर रखते हैं; बंधन पसंद नहीं।', 'An optimistic, free mind: ideals and faith keep it up; you dislike being tied down.'),
    ('मन व्यावहारिक और संयमी: भावनाएँ कम दिखाते हैं; ज़िम्मेदारी का बोझ मन पर रहता है।', 'A practical, restrained mind: you show little emotion; the weight of duty sits on you.'),
    ('मन अलग और विचारशील: भीड़ में अकेला महसूस करना; मित्रों और बड़े उद्देश्य से जुड़ाव।', 'A detached, thoughtful mind: feeling alone in a crowd; drawn to friends and larger causes.'),
    ('मन कोमल, कल्पनाशील और करुणामय: दूसरों का दुख अपना लेते हैं; सीमाएँ तय करना सीखें।', 'A soft, imaginative, compassionate mind: you take on others’ pain; learn to set limits.'),
]
AGE_STAGE = [(0, 12, ('बचपन', 'childhood')), (12, 22, ('पढ़ाई और किशोरावस्था', 'school years and youth')), (22, 35, ('काम और घर बसाने के वर्ष', 'the years of work and settling down')),
             (35, 50, ('मध्य जीवन', 'middle life')), (50, 65, ('परिपक्व वर्ष', 'the mature years')), (65, 130, ('जीवन की संध्या', 'later life'))]
PHASE_TONE = {
    'good': ('यह जीवन का सहारा देने वाला अध्याय है: प्रयास का फल आसानी से मिलता है।', 'This is a supportive chapter of life: effort pays off more easily.'),
    'mixed': ('यह मिला-जुला अध्याय है: कुछ दरवाज़े खुलते हैं, कुछ बंद होते हैं।', 'This is a mixed chapter: some doors open, others close.'),
    'hard': ('यह कठिन अध्याय है: दबाव, देरी या नुकसान के दौर; पर यही वर्ष सबसे अधिक सिखाते हैं।', 'This is a hard chapter: phases of pressure, delay or loss; but these years also teach the most.'),
}


def pick(entry, n=0):
    """One wording from a table entry: a (hindi, english) pair, or a list of such pairs used in turn (n counts uses)."""
    return entry[n % len(entry)] if isinstance(entry, list) else entry
