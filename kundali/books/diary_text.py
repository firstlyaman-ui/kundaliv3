"""Text library of The Life Diary. Written only for the Diary; no other report uses it.

Every entry is a (Hindi, English) pair. Placeholders: {A} = the part of life being read (a noun phrase), {P} = a planet.
The Diary is told as plain prose: no scores, no strong/weak labels, and a technical word only inside the small
"why the chart says this" notes, with its meaning given in the same line."""

PL = {'Sun': ('सूर्य', 'the Sun'), 'Moon': ('चंद्रमा', 'the Moon'), 'Mars': ('मंगल', 'Mars'), 'Mercury': ('बुध', 'Mercury'),
      'Jupiter': ('गुरु', 'Jupiter'), 'Venus': ('शुक्र', 'Venus'), 'Saturn': ('शनि', 'Saturn'), 'Rahu': ('राहु', 'Rahu'), 'Ketu': ('केतु', 'Ketu')}

SIGN = [('मेष', 'Aries'), ('वृषभ', 'Taurus'), ('मिथुन', 'Gemini'), ('कर्क', 'Cancer'), ('सिंह', 'Leo'), ('कन्या', 'Virgo'),
        ('तुला', 'Libra'), ('वृश्चिक', 'Scorpio'), ('धनु', 'Sagittarius'), ('मकर', 'Capricorn'), ('कुंभ', 'Aquarius'), ('मीन', 'Pisces')]

# The twelve parts of life (houses), as plain noun phrases.
HOUSE = {1: ('आपका शरीर, स्वास्थ्य और व्यक्तित्व', 'your body, health and personality'),
         2: ('जमा धन, परिवार और वाणी', 'savings, family and speech'),
         3: ('आपका अपना प्रयास, साहस, छोटे भाई-बहन और छोटी यात्राएँ', 'your own effort, courage, younger siblings and short trips'),
         4: ('घर, माँ, संपत्ति और मन की शांति', 'home, mother, property and peace of mind'),
         5: ('संतान, पढ़ाई, बुद्धि और प्रेम', 'children, studies, intelligence and romance'),
         6: ('रोज़ का काम, रोग, कर्ज़, विवाद और विरोधी', 'daily work, illness, debt, disputes and rivals'),
         7: ('विवाह, साझेदार और लोगों से लेन-देन', 'marriage, partners and dealings with the public'),
         8: ('अचानक घटनाएँ, छिपी बातें, विरासत और लंबी बीमारी', 'sudden events, hidden matters, inheritance and long illness'),
         9: ('भाग्य, पिता, गुरु, धर्म और लंबी यात्राएँ', 'luck, father, teachers, faith and long journeys'),
         10: ('करियर, पद और प्रतिष्ठा', 'career, position and reputation'),
         11: ('आमदनी, लाभ, बड़े भाई-बहन और मित्र', 'income, gains, elder siblings and friends'),
         12: ('ख़र्च, विदेश, नींद और त्याग', 'expenses, foreign lands, sleep and letting go')}
HOUSE_SHORT = {1: ('स्वयं', 'your own self and body'), 2: ('धन-परिवार', 'savings and family'), 3: ('प्रयास-भाई-बहन', 'effort and siblings'), 4: ('घर-माँ', 'home and mother'),
               5: ('संतान-पढ़ाई', 'children and studies'), 6: ('रोग-कर्ज़-विवाद', 'illness, debt and disputes'), 7: ('विवाह-साझेदारी', 'marriage and partners'),
               8: ('अचानक बदलाव', 'sudden change'), 9: ('भाग्य-पिता-धर्म', 'luck, father and faith'), 10: ('करियर', 'career'),
               11: ('आमदनी-मित्र', 'income and friends'), 12: ('ख़र्च-विदेश', 'expenses and foreign lands')}

# Where the ruler of a part of life goes decides what that part gets tied to.
LINK = {1: ('इसलिए {A} का मामला सीधे आपसे जुड़ा है: इसे आप अपने फ़ैसलों से बनाते हैं, और यही आपकी अपनी पहचान का हिस्सा बन जाता है।',
            'so {A} is bound up with you yourself: you shape it by your own choices, and it becomes part of how you see yourself.'),
        2: ('इसलिए {A} का मामला धन और परिवार से जुड़ा है: इसका असर आपकी बचत पर पड़ता है, और परिवार की इसमें बात चलती है।',
            'so {A} is linked with money and family: it affects your savings, and the family has a say in it.'),
        3: ('इसलिए {A} का मामला आपके अपने प्रयास और हिम्मत से चलता है: यह पहल करने से मिलता है, इंतज़ार करने से नहीं।',
            'so {A} runs on your own effort and nerve: it comes when you take the first step, not when you wait.'),
        4: ('इसलिए {A} का मामला घर और मन की शांति से जुड़ा है: घर ठीक हो तो यह भी ठीक रहता है, और इसका असर सबसे पहले घर में दिखता है।',
            'so {A} is linked with home and peace of mind: when home is settled it settles too, and home is where it shows first.'),
        5: ('इसलिए {A} का मामला बुद्धि, पढ़ाई और संतान से जुड़ा है: सोच-समझकर बनाई योजना इसमें सबसे अधिक काम आती है।',
            'so {A} is linked with intelligence, learning and children: careful thought and planning are what make it work.'),
        6: ('इसलिए {A} का मामला मेहनत, प्रतियोगिता और कुछ खींचतान के साथ आता है: रोग, कर्ज़, विवाद या भारी काम इसमें मिल जाते हैं। यह लड़कर मिलता है, अपने-आप नहीं।',
            'so {A} comes with hard work, competition and some friction: illness, debt, disputes or heavy duties get mixed into it. It is won by struggle, not handed over.'),
        7: ('इसलिए {A} का मामला दूसरे लोगों और साझेदारों से जुड़ा है: यह लोगों से लेन-देन के रास्ते चलता है, और जीवनसाथी या साझेदार इस पर असर डालते हैं।',
            'so {A} is linked with other people and partners: it moves through your dealings with others, and a spouse or partner affects it.'),
        8: ('इसलिए {A} का मामला अचानक मोड़ों और छिपी बातों से गुज़रता है: टिकने से पहले रुकावट, देरी या झटके आते हैं, और यह आपको भीतर से बदल देता है।',
            'so {A} goes through sudden turns and hidden matters: breaks, delays or shocks come before it settles, and it changes you from the inside.'),
        9: ('इसलिए {A} के मामले को भाग्य, बड़ों और धर्म का सहारा है: सही समय पर मदद आती है, अक्सर पिता, गुरु या किसी बड़े के माध्यम से।',
            'so {A} is backed by luck, elders and faith: help comes at the right moment, often through a father, a teacher or an older person.'),
        10: ('इसलिए {A} का मामला करियर और समाज में आपकी छवि से जुड़ा है: यह दूसरों को दिखता है और आपके काम के साथ बढ़ता है।',
             'so {A} is tied to your career and standing: other people see it, and it grows along with your work.'),
        11: ('इसलिए {A} का मामला आमदनी और लाभ से जुड़ा है: इससे कुछ हासिल होता है, और मित्र या जान-पहचान इसमें मदद करते हैं।',
             'so {A} is linked with income and gains: it brings returns, and friends or contacts help it along.'),
        12: ('इसलिए {A} के मामले में दूरी, ख़र्च या कुछ छोड़ना शामिल है: यह घर से दूर या विदेश में हो सकता है, अनुमान से अधिक ख़र्च करा सकता है, या शांति देने से पहले खोने जैसा लग सकता है।',
             'so {A} involves distance, expense or letting go: it may happen far from home or abroad, cost more than you expect, or feel like a loss before it brings peace.')}

# How well a planet is placed, in everyday words.
DIG = {'exalted': ('वहाँ वह अपनी सबसे अच्छी अवस्था में है, इसलिए पूरा फल देता है।', 'There it is at its very best, so it gives its full result.'),
       'moolatrikona': ('वहाँ वह अपने सबसे सहज स्थान पर है, इसलिए भरोसेमंद ढंग से काम करता है।', 'There it is in its most natural seat, so it works reliably.'),
       'own': ('वहाँ वह अपने ही घर में है, इसलिए आराम से और भरोसे से काम करता है।', 'There it is in its own home, so it works comfortably and reliably.'),
       'great friend': ('वहाँ वह बहुत मित्र स्थान पर है, इसलिए अच्छा काम करता है।', 'There it is among close friends, so it works well.'),
       'friend': [('वहाँ वह मित्र स्थान पर है, इसलिए ठीक से काम करता है।', 'There it is in friendly ground, so it works well enough.'),
                  ('वहाँ उसे मित्र का सहारा मिलता है, इसलिए वह अपना काम ठीक-ठाक कर लेता है।', 'There it has a friend to lean on, so it does its work fairly well.'),
                  ('वहाँ का माहौल उसके अनुकूल है, इसलिए उसका फल सामान्यतः समय पर आता है।', 'The setting there suits it, so its result usually arrives on time.')],
       'neutral': [('वहाँ वह न अच्छे न बुरे स्थान पर है; फल आपके प्रयास पर अधिक टिकता है।', 'There it is on neutral ground; the result depends more on your own effort.'),
                   ('वहाँ उसे न मदद मिलती है न रुकावट; जितना आप करेंगे, उतना वह देगा।', 'There it gets neither help nor hindrance; it gives back about as much as you put in.'),
                   ('वहाँ वह तटस्थ है, इसलिए इसका फल बाकी कुंडली और आपके चुनावों से तय होता है।', 'There it is impartial, so its result is shaped by the rest of the chart and by your choices.')],
       'enemy': [('वहाँ वह असहज स्थान पर है, इसलिए खिंचाव के साथ काम करता है और पूरा फल देर से देता है।', 'There it is in uncomfortable ground, so it works against friction and gives its result late or only in part.'),
                 ('वहाँ वह शत्रु के घर में है, इसलिए इसका फल पाने के लिए अधिक मेहनत लगती है।', 'There it sits in an unfriendly house, so its result takes more effort to draw out.'),
                 ('वहाँ उसे सहयोग कम मिलता है; फल आता है, पर देर से और कुछ कम।', 'There it finds little support; the result comes, but late and somewhat reduced.')],
       'great enemy': ('वहाँ वह बहुत असहज स्थान पर है, इसलिए इसके फल में बार-बार अड़चन आती है।', 'There it is in hostile ground, so its results keep meeting obstacles.'),
       'debilitated': ('वहाँ वह अपनी सबसे कमज़ोर अवस्था में है, इसलिए इसका फल अपने-आप नहीं मिलता।', 'There it is at its weakest, so its results do not come on their own.')}
NB = ('पर कुंडली में एक दूसरा ग्रह इस कमज़ोरी को संभाल लेता है: शुरुआत कठिन रहती है, और बाद में यही कमज़ोरी ताक़त बन जाती है।',
      'But another planet in the chart props this weakness up: the start is hard, and later the same weakness turns into a strength.')
COMBUST = [('यह सूर्य के बहुत पास भी है, इसलिए इसकी अपनी आवाज़ दब जाती है: इसका फल दूसरों के नाम हो सकता है या देर से दिखता है।',
            'It is also very close to the Sun, so its own voice gets drowned out: its results may be credited to others or show up late.'),
           ('सूर्य के बहुत पास होने से इसकी चमक कम पड़ती है, इसलिए यहाँ अपनी मेहनत को दिखाना और लिखकर रखना काम आता है।',
            'Being very close to the Sun dims it, so here it helps to make your effort visible and keep a record of it.'),
           ('सूर्य से इसकी नज़दीकी इसके फल को थोड़ा पीछे कर देती है: नतीजा आता है, पर पहचान बाद में मिलती है।',
            'Its closeness to the Sun holds its results back a little: the result comes, but the recognition comes later.')]
EMPTY = [('इस हिस्से में कोई ग्रह नहीं बैठा, इसलिए इसका फल ज़्यादातर इसके स्वामी ग्रह पर टिका है।', 'No planet sits in this part of the chart, so its results rest mostly on its ruling planet.'),
         ('यहाँ कोई ग्रह नहीं है; इस हिस्से की कहानी इसका स्वामी ग्रह ही लिखता है।', 'No planet sits here; this part of life follows its ruling planet.'),
         ('यह हिस्सा ख़ाली है, जो न अच्छा है न बुरा: इसका फल इसके स्वामी ग्रह की स्थिति से तय होता है।', 'This part of the chart is empty, which is neither good nor bad: its results follow where its ruling planet sits.')]
RETRO = ('जन्म के समय यह उल्टी चाल में था, इसलिए इसके काम दोबारा करने पड़ते हैं; फल पहली बार में नहीं, दूसरी कोशिश में मिलता है।',
         'At birth it was moving backwards in the sky, so its matters need doing twice; the result comes on the second attempt, not the first.')

# What each planet does when it sits inside a part of life.
OCC = {'Sun': ('सूर्य यहाँ बैठा है: {A} में आत्मसम्मान, अधिकार और आगे रहने की चाह आती है, साथ ही अहं का टकराव भी। सरकार या ऊँचे पद के लोग इसमें भूमिका निभाते हैं।',
               'The Sun sits here: it brings pride, authority and the wish to lead into {A}, and with them clashes of ego. Government or senior people play a part in it.'),
       'Moon': ('चंद्रमा यहाँ बैठा है: {A} आपके मन के साथ ऊपर-नीचे होता है। यह भावुक और बदलता रहने वाला मामला है, और घर की स्त्रियाँ इससे जुड़ी रहती हैं।',
                'The Moon sits here: {A} rises and falls with your moods. It is a changeable, feeling matter, and the women of the family are close to it.'),
       'Mars': ('मंगल यहाँ बैठा है: {A} में ऊर्जा, तेज़ी और लड़ने की हिम्मत आती है, पर साथ में ग़ुस्सा, जल्दबाज़ी, चोट और झगड़े का ख़तरा भी।',
                'Mars sits here: it brings energy, speed and fighting spirit into {A}, but also anger, haste, cuts and quarrels.'),
       'Mercury': ('बुध यहाँ बैठा है: {A} बातचीत, हिसाब, व्यापार और काग़ज़ी काम से चलता है। चतुराई काम आती है, पर ज़रूरत से ज़्यादा सोचने की आदत भी आती है।',
                   'Mercury sits here: {A} moves through talk, accounts, trade and paperwork. Cleverness helps, and so does a habit of overthinking.'),
       'Jupiter': ('गुरु यहाँ बैठा है: सबसे रक्षा करने वाला ग्रह {A} की रखवाली करता है। यह बढ़त, अच्छी सलाह और मुश्किल से निकलने का रास्ता देता है।',
                   'Jupiter sits here: the most protective planet stands guard over {A}. It brings growth, good advice and a way out of trouble.'),
       'Venus': ('शुक्र यहाँ बैठा है: {A} में आराम, आकर्षण, सुंदरता और सहजता आती है, साथ में भोग और ख़र्च की रुचि भी।',
                 'Venus sits here: it brings comfort, charm, beauty and ease into {A}, along with a taste for pleasure and spending.'),
       'Saturn': ('शनि यहाँ बैठा है: {A} धीरे और ज़िम्मेदारी के साथ आता है। देरी, मेहनत और गंभीरता इसका हिस्सा हैं, पर शनि जो बनाता है वह टिकता है।',
                  'Saturn sits here: {A} comes slowly and with responsibility. Delay, hard work and seriousness are part of it, but what Saturn builds lasts.'),
       'Rahu': ('राहु यहाँ बैठा है: {A} में बड़ी भूख और अनोखे मोड़ आते हैं: विदेशी या अलग तरह के लोग और चीज़ें, अचानक उछाल, और भ्रम या गुमराह होने का ख़तरा।',
                'Rahu sits here: it brings a big hunger and unusual turns into {A}: foreign or unconventional people and things, sudden rises, and the risk of confusion or being misled.'),
       'Ketu': ('केतु यहाँ बैठा है: {A} में एक तरह की उदासीनता या अधूरापन रहता है; रुचि घट सकती है, अलगाव आ सकता है, या आप सामान्य से कुछ गहरा खोजते हैं।',
                'Ketu sits here: {A} carries a sense of detachment or something missing; interest may fade, separations may come, or you look for something deeper than the usual.')}

# A planet looking at a part of life from where it sits.
ASPECT = {'Jupiter': ('गुरु अपनी जगह से इस पर दृष्टि डालता है, और यह इसकी रक्षा करता है: यहाँ की परेशानियों का हल निकल आता है।',
                      'Jupiter looks at it from where it sits, and that protects it: problems here find a way out.'),
          'Saturn': ('शनि इस पर दृष्टि डालता है: देरी, ज़िम्मेदारी और एक भारीपन जुड़ता है, पर टिके रहने की ताक़त भी।',
                     'Saturn looks at it, adding delay, duty and a heavy feeling, but also staying power.'),
          'Mars': ('मंगल इस पर दृष्टि डालता है: गरमी, तेज़ी, बहस और अधीरता जुड़ती है।', 'Mars looks at it, adding heat: speed, arguments and impatience.'),
          'Sun': ('सूर्य इस पर दृष्टि डालता है: अहं और अधिकार का रंग जुड़ता है।', 'The Sun looks at it, adding pride and a question of who is in charge.'),
          'Moon': ('चंद्रमा इस पर दृष्टि डालता है: भावना और उतार-चढ़ाव जुड़ता है।', 'The Moon looks at it, adding feeling and ups and downs.'),
          'Mercury': ('बुध इस पर दृष्टि डालता है: बातचीत, तर्क और लेन-देन जुड़ता है।', 'Mercury looks at it, adding talk, reasoning and give-and-take.'),
          'Venus': ('शुक्र इस पर दृष्टि डालता है: मिठास, आराम और आकर्षण जुड़ता है।', 'Venus looks at it, adding sweetness, comfort and attraction.')}

# The character a sign gives to whatever part of life falls in it.
SIGN_STYLE = [('तेज़, साहसी और अधीर', 'quick, bold and impatient'), ('स्थिर, आराम-पसंद और धीरे बदलने वाला', 'steady, comfort-loving and slow to change'),
              ('बातूनी, चंचल और कई दिशाओं वाला', 'talkative, restless and many-sided'), ('भावुक, रक्षा करने वाला और घर-केंद्रित', 'emotional, protective and home-centred'),
              ('स्वाभिमानी, उदार और दिखने की चाह वाला', 'proud, generous and attention-loving'), ('सावधान, व्यावहारिक और कमियाँ ढूँढने वाला', 'careful, practical and quick to find faults'),
              ('संतुलित, मिलनसार और न्याय-प्रिय', 'balanced, sociable and fairness-minded'), ('गहरा, गुप्त और तीव्र', 'intense, private and deep'),
              ('खुला, सिद्धांतवादी और स्वतंत्रता-प्रिय', 'open, principled and freedom-loving'), ('गंभीर, व्यावहारिक और धीरे-धीरे बनने वाला', 'serious, practical and slow-building'),
              ('अनोखा, थोड़ा अलग-थलग और समूह-प्रिय', 'unusual, a little detached and group-minded'), ('कोमल, कल्पनाशील और देने वाला', 'gentle, imaginative and giving')]

# ---------------------------------------------------------------- the person
LAGNA = [
    ('आप सीधे, तेज़ और पहल करने वाले व्यक्ति हैं। जो सोचते हैं वह कर डालते हैं, और रुककर इंतज़ार करना आपको सबसे कठिन लगता है। आप में साहस है और आप दूसरों से पहले क़दम उठाते हैं; पर यही तेज़ी जल्दबाज़ी, ग़ुस्से और अधूरे छोड़े कामों में बदल सकती है। सिर और चेहरे पर चोट या गर्मी से जुड़ी परेशानी का ध्यान रखें। आपकी सीख: शुरू करना आपका गुण है, पूरा करना आपकी साधना।',
     'You are direct, quick and a starter. What you think, you do, and waiting is the hardest thing you are asked to do. You have courage and you move before others do; but the same speed turns into haste, temper and half-finished work. Watch for injuries to the head and face and for heat-related trouble. Your lesson: starting is your gift; finishing is your practice.'),
    ('आप धैर्यवान, भरोसेमंद और आराम-पसंद व्यक्ति हैं। आप धीरे-धीरे बनाते हैं और जो बनाते हैं उसे पकड़कर रखते हैं: पैसा, रिश्ते, चीज़ें। लोग आपकी स्थिरता पर भरोसा करते हैं। आपको उलझाने वाली बात ज़िद और बदलाव से बचना है; आप कभी-कभी उस चीज़ से भी चिपके रहते हैं जो अब काम की नहीं रही। गला, गर्दन और खान-पान से जुड़ा वज़न ध्यान माँगते हैं। आपकी सीख: स्थिरता अच्छी है, जड़ता नहीं।',
     'You are patient, dependable and fond of comfort. You build slowly and you hold on to what you build: money, relationships, possessions. People trust your steadiness. What trips you up is stubbornness and a dislike of change; you sometimes hold on to things that no longer serve you. The throat, neck and diet-related weight need attention. Your lesson: steadiness is good; standing still is not.'),
    ('आप जिज्ञासु, बातूनी और तेज़ दिमाग़ वाले व्यक्ति हैं। आप एक साथ कई बातें सोचते हैं, जल्दी सीखते हैं और लोगों से आसानी से जुड़ते हैं। आपकी परेशानी बिखराव है: बहुत-सी शुरुआतें, कम गहराई, और मन जो कभी शांत नहीं बैठता। साँस, कंधे, हाथ और नसों की बेचैनी का ध्यान रखें। आपकी सीख: कुछ चीज़ों को गहराई तक ले जाइए।',
     'You are curious, talkative and quick-minded. You think about several things at once, learn fast and connect with people easily. Your trouble is scatter: many beginnings, little depth, and a mind that never sits still. Look after the lungs, shoulders, hands and nerves. Your lesson: take a few things all the way down.'),
    ('आप भावुक, रक्षा करने वाले और परिवार से गहराई से जुड़े व्यक्ति हैं। घर और अपने लोग आपके फ़ैसलों के केंद्र में रहते हैं, और आप दूसरों का ख़याल बिना कहे रख लेते हैं। आप जितने दिखते हैं उससे कहीं अधिक निजी हैं। आपको उलझाने वाली बात हर मूड को दिल पर लेना है, उन भावनाओं को भी जो आपकी नहीं हैं। पेट, छाती और पानी से जुड़ी परेशानियों का ध्यान रखें। आपकी सीख: दूसरों को सँभालते हुए अपने को न खोएँ।',
     'You are emotional, protective and deeply tied to family. Home and your own people sit at the centre of your decisions, and you look after others without being asked. You are far more private than you appear. What trips you up is taking every mood to heart, even feelings that are not yours to carry. Look after the stomach, chest and anything to do with fluids. Your lesson: care for others without losing yourself.'),
    ('आप स्वाभिमानी, उदार और नेतृत्व करने वाले व्यक्ति हैं। आप चाहते हैं कि आपको देखा और माना जाए, और जब आपको ज़िम्मेदारी मिलती है तो आप उसे शान से निभाते हैं। आप दिल के बड़े हैं। आपको उलझाने वाली बात अहं है: आलोचना चुभती है, और झुकना कठिन लगता है। दिल, पीठ और आँखों का ध्यान रखें। आपकी सीख: सम्मान माँगने से नहीं, देने से बढ़ता है।',
     'You are proud, generous and a natural leader. You want to be seen and valued, and when you are given responsibility you carry it with dignity. You have a big heart. What trips you up is ego: criticism stings, and bending is hard. Look after the heart, the back and the eyes. Your lesson: respect grows by giving it, not by asking for it.'),
    ('आप सावधान, मेहनती और बारीकी से देखने वाले व्यक्ति हैं। आप चीज़ों को ठीक करना चाहते हैं, हिसाब रखते हैं और सेवा में अच्छे हैं। लोग आप पर काम के मामले में भरोसा करते हैं। आपको उलझाने वाली बात चिंता और कमियाँ निकालने की आदत है, जो सबसे अधिक आप पर ही लागू होती है। पेट, आँतों और पाचन का ध्यान रखें। आपकी सीख: "काफ़ी अच्छा" को भी कभी-कभी पूरा मान लीजिए।',
     'You are careful, hard-working and notice detail. You want to fix things, you keep accounts, and you are good at service. People trust you with work. What trips you up is worry and fault-finding, aimed hardest at yourself. Look after the stomach, intestines and digestion. Your lesson: sometimes let "good enough" be finished.'),
    ('आप संतुलित, विनम्र और रिश्तों में समझदार व्यक्ति हैं। आप न्याय चाहते हैं, सबको साथ लेकर चलते हैं और सुंदरता की परख रखते हैं। लोग आपके साथ सहज महसूस करते हैं। आपको उलझाने वाली बात फ़ैसले को टालना और सबको ख़ुश रखने की कोशिश है, जिसमें आपकी अपनी बात दब जाती है। कमर, गुर्दे और त्वचा का ध्यान रखें। आपकी सीख: "ना" कहना भी संतुलन का हिस्सा है।',
     'You are balanced, polite and wise about relationships. You want fairness, you bring people together, and you have an eye for beauty. People feel at ease with you. What trips you up is putting off decisions and trying to please everyone, which buries what you yourself want. Look after the lower back, kidneys and skin. Your lesson: saying "no" is part of balance too.'),
    ('आप गहरे, तीव्र और भीतर से बहुत मज़बूत व्यक्ति हैं। आप सतह से नीचे देखते हैं, भेद जल्दी पकड़ते हैं और संकट में शांत रहते हैं। आप जिस पर भरोसा करते हैं, पूरी तरह करते हैं। आपको उलझाने वाली बात शक, गुप्तता और चोट को लंबे समय तक मन में रखना है। जननांग, मूत्र-तंत्र और छिपे रोगों की नियमित जाँच कराएँ। आपकी सीख: बदला नहीं, बदलाव।',
     'You are deep, intense and very strong inside. You look under the surface, catch secrets quickly and stay calm in a crisis. When you trust, you trust fully. What trips you up is suspicion, secrecy and holding on to a hurt for a long time. Have the reproductive and urinary system, and hidden illnesses, checked regularly. Your lesson: transformation, not revenge.'),
    ('आप खुले, आशावादी और सिद्धांतों वाले व्यक्ति हैं। आप सच बोलते हैं, ज्ञान और यात्रा से प्यार करते हैं, और बँधना पसंद नहीं करते। लोग आपको सलाह के लिए ढूँढते हैं। आपको उलझाने वाली बात ज़रूरत से ज़्यादा भरोसा, बड़े वादे और उपदेश देने की आदत है। जाँघ, कूल्हे और लिवर का ध्यान रखें। आपकी सीख: सच के साथ कोमलता भी रखें।',
     'You are open, hopeful and a person of principle. You speak the truth, love learning and travel, and dislike being tied down. People come to you for advice. What trips you up is over-trusting, promising too much and preaching. Look after the thighs, hips and liver. Your lesson: tell the truth, and tell it gently.'),
    ('आप गंभीर, मेहनती और लंबी दौड़ के व्यक्ति हैं। आप धीरे-धीरे ऊपर चढ़ते हैं, ज़िम्मेदारी जल्दी उठा लेते हैं और व्यावहारिक फ़ैसले करते हैं। आपकी सफलता अक्सर देर से आती है, पर टिकती है। आपको उलझाने वाली बात चिंता, कठोरता और ख़ुशी को टालते जाना है। घुटने, हड्डियाँ, दाँत और जोड़ ध्यान माँगते हैं। आपकी सीख: रास्ते का आनंद लेना भी काम का हिस्सा है।',
     'You are serious, hard-working and built for the long run. You climb slowly, take on responsibility early and make practical decisions. Your success often comes late, but it lasts. What trips you up is worry, hardness and postponing joy. The knees, bones, teeth and joints need care. Your lesson: enjoying the road is part of the work.'),
    ('आप अलग सोच वाले, स्वतंत्र और समाज की परवाह करने वाले व्यक्ति हैं। आप भीड़ के पीछे नहीं चलते, नई चीज़ें आपको खींचती हैं और आपके मित्र हर तरह के लोग होते हैं। आपको उलझाने वाली बात भावनाओं से दूरी और ज़िद है: आप सही होते हुए भी ठंडे लग सकते हैं। पिंडलियाँ, टखने और रक्त-संचार का ध्यान रखें। आपकी सीख: सिद्धांत के साथ अपनापन भी दिखाएँ।',
     'You think differently, value your freedom and care about society. You do not follow the crowd, new things pull you, and your friends come from every walk of life. What trips you up is distance from feelings and stubbornness: you can seem cold even when you are right. Look after the calves, ankles and circulation. Your lesson: show warmth along with your principles.'),
    ('आप कोमल, कल्पनाशील और दयालु व्यक्ति हैं। आप दूसरों का दुख महसूस करते हैं, कला, संगीत या आध्यात्म की ओर खिंचते हैं, और बिना बदले की उम्मीद के देते हैं। आपको उलझाने वाली बात सीमाएँ न बना पाना, सपनों में खो जाना और कठिन सच से बचना है। पैरों, नींद और नशे की आदतों का ध्यान रखें। आपकी सीख: दया के साथ सीमा भी।',
     'You are gentle, imaginative and kind. You feel other people\'s pain, you are drawn to art, music or the spiritual, and you give without expecting a return. What trips you up is not setting limits, drifting into dreams and avoiding hard truths. Look after your feet, your sleep and any habit of escape. Your lesson: kindness, with boundaries.')]

MOON_SIGN = [
    ('आपका मन तेज़ है: भावना आती है, भड़कती है और जल्दी ठंडी हो जाती है। आप मन की बात तुरंत कह देते हैं।', 'Your mind is quick: feelings come, flare up and cool down fast. You say what you feel at once.'),
    ('आपका मन स्थिर और संतोषी है: आराम, अच्छा खाना और अपने लोग इसे शांत रखते हैं। आप जल्दी विचलित नहीं होते, पर नाराज़ होने पर देर तक नहीं भूलते।', 'Your mind is steady and content: comfort, good food and your own people keep it calm. You are not easily shaken, but once upset you do not forget quickly.'),
    ('आपका मन चंचल और जिज्ञासु है: बात करना, पढ़ना और नई जानकारी इसे जीवित रखते हैं। एक साथ दो बातें सोचने से चिंता बढ़ती है।', 'Your mind is restless and curious: talking, reading and new information keep it alive. Thinking two things at once is what breeds worry.'),
    ('आपका मन गहरा भावुक है: घर, माँ और अपनापन इसे सहारा देते हैं। यह दूसरों के मूड को सोख लेता है, इसलिए अकेले शांत समय की ज़रूरत है।', 'Your mind is deeply emotional: home, mother and belonging hold it up. It soaks up other people\'s moods, so it needs quiet time alone.'),
    ('आपका मन स्वाभिमानी और गर्म है: सम्मान मिले तो खिलता है, उपेक्षा मिले तो बुझ जाता है।', 'Your mind is proud and warm: it blooms when respected and sinks when ignored.'),
    ('आपका मन विश्लेषण करने वाला है: यह हर बात को जाँचता है और छोटी कमियों पर अटक जाता है। चिंता इसकी सबसे बड़ी आदत है।', 'Your mind analyses: it checks everything and gets stuck on small flaws. Worry is its strongest habit.'),
    ('आपका मन मेल-जोल चाहता है: अच्छा साथ और सुंदर माहौल इसे संतुलित रखते हैं; झगड़ा और अकेलापन इसे जल्दी बेचैन करते हैं।', 'Your mind wants company: good people and pleasant surroundings keep it balanced; quarrels and loneliness unsettle it quickly.'),
    ('आपका मन तीव्र और गहरा है: भावनाएँ भीतर रहती हैं, बाहर कम दिखती हैं। चोट को यह लंबे समय तक रखता है और भरोसा धीरे-धीरे करता है।', 'Your mind is intense and deep: feelings stay inside and show little on the surface. It keeps a hurt for a long time and trusts slowly.'),
    ('आपका मन आशावादी और खुला है: आदर्श और विश्वास इसे ऊपर रखते हैं; बँधना इसे अच्छा नहीं लगता।', 'Your mind is hopeful and open: ideals and faith keep it up; being tied down does not suit it.'),
    ('आपका मन गंभीर और व्यावहारिक है: भावनाओं को यह काम और ज़िम्मेदारी के पीछे रखता है, और भीतर अकेलापन महसूस कर सकता है।', 'Your mind is serious and practical: it puts feelings behind work and duty, and can feel lonely inside.'),
    ('आपका मन स्वतंत्र और विचारशील है: यह भावनाओं को भी तर्क से देखता है, और अपनी जगह की ज़रूरत रखता है।', 'Your mind is independent and thoughtful: it looks at feelings through reason, and it needs its own space.'),
    ('आपका मन कोमल, कल्पनाशील और दयालु है: यह जल्दी पसीजता है, और शोर-शराबे से थक जाता है।', 'Your mind is soft, imaginative and kind: it melts easily, and noise and crowds tire it.')]

NAK = [
    ('अश्विनी: जल्दी काम करने वाले, मदद को तैयार, और इलाज या बचाव के काम में कुशल।', 'Ashwini: quick to act, ready to help, and gifted at healing or rescue.'),
    ('भरणी: सहनशील और दृढ़; जीवन के भारी बोझ उठा सकते हैं, पर भावनाएँ तीव्र रहती हैं।', 'Bharani: enduring and firm; you can carry heavy loads, but your feelings run strong.'),
    ('कृत्तिका: तीखे, साफ़ बोलने वाले, और ग़लत बात को काटकर अलग करने वाले।', 'Krittika: sharp, plain-spoken, and quick to cut away what is false.'),
    ('रोहिणी: आकर्षक, सुंदरता और आराम के प्रेमी, और चीज़ों को बढ़ाने वाले।', 'Rohini: attractive, a lover of beauty and comfort, and good at making things grow.'),
    ('मृगशिरा: खोजी और जिज्ञासु; हमेशा कुछ नया ढूँढते हैं, और संतोष देर से मिलता है।', 'Mrigashira: a seeker, curious; always looking for something new, and slow to feel satisfied.'),
    ('आर्द्रा: तेज़ बुद्धि, तूफ़ान के बाद नया बनाने वाले; पर मन में उथल-पुथल रहती है।', 'Ardra: sharp-minded, someone who rebuilds after a storm; but the mind goes through turmoil.'),
    ('पुनर्वसु: बार-बार लौटकर फिर से खड़े होने वाले, आशावादी और संतोषी।', 'Punarvasu: someone who returns and rises again, hopeful and content.'),
    ('पुष्य: पालन-पोषण करने वाले, ज़िम्मेदार और भरोसेमंद; परंपरा का आदर करने वाले।', 'Pushya: nurturing, responsible and dependable; respectful of tradition.'),
    ('आश्लेषा: तेज़ समझ वाले, लोगों को पढ़ने वाले; पर शक और पकड़ बनाए रखने की आदत।', 'Ashlesha: perceptive, a reader of people; but with a habit of suspicion and holding on.'),
    ('मघा: वंश और सम्मान से जुड़े, नेतृत्व करने वाले, और बड़ों का आदर करने वाले।', 'Magha: tied to lineage and honour, a leader, and respectful of elders.'),
    ('पूर्वा फाल्गुनी: आनंद, प्रेम और रचनात्मकता के प्रेमी; आराम और मेल-जोल पसंद।', 'Purva Phalguni: a lover of pleasure, romance and creativity; fond of ease and company.'),
    ('उत्तरा फाल्गुनी: वचन निभाने वाले, मददगार और रिश्तों में भरोसेमंद।', 'Uttara Phalguni: someone who keeps promises, helpful and reliable in relationships.'),
    ('हस्त: हाथ के हुनर वाले, चतुर और व्यावहारिक; काम को सलीक़े से करने वाले।', 'Hasta: skilled with the hands, clever and practical; neat in how you work.'),
    ('चित्रा: रचने वाले और सुंदर बनाने वाले; अपनी छवि का ध्यान रखने वाले।', 'Chitra: a maker who creates beautiful things; careful about your own image.'),
    ('स्वाति: स्वतंत्र, लचीले और व्यापार में कुशल; हवा की तरह अपनी राह चलने वाले।', 'Swati: independent, flexible and good at trade; you go your own way like the wind.'),
    ('विशाखा: लक्ष्य पर अड़े रहने वाले, महत्वाकांक्षी; जीत के लिए लंबा इंतज़ार कर सकते हैं।', 'Vishakha: fixed on a goal and ambitious; you can wait a long time to win.'),
    ('अनुराधा: मित्रता निभाने वाले, अनुशासित, और कठिन जगह में भी साथ बनाने वाले।', 'Anuradha: loyal in friendship, disciplined, and able to build bonds even in hard places.'),
    ('ज्येष्ठा: बड़ी ज़िम्मेदारी उठाने वाले, रक्षक; पर भीतर अकेलापन और असुरक्षा।', 'Jyeshtha: someone who carries big responsibility and protects others; but with loneliness and insecurity inside.'),
    ('मूल: जड़ तक जाने वाले; पुराना तोड़कर नया बनाने वाले, सच की खोज करने वाले।', 'Mula: someone who goes to the root; who breaks the old to build the new, and searches for the truth.'),
    ('पूर्वाषाढ़ा: अजेय भावना वाले, जोश से भरे, और अपनी बात मनवाने वाले।', 'Purva Ashadha: with an unbeatable spirit, full of energy, and able to win people over.'),
    ('उत्तराषाढ़ा: धीमी पर पक्की जीत वाले, सिद्धांतों पर टिके और ज़िम्मेदार।', 'Uttara Ashadha: someone whose victories are slow but final; principled and responsible.'),
    ('श्रवण: सुनने और सीखने वाले; ज्ञान को आगे बाँटने वाले।', 'Shravana: a listener and a learner; someone who passes knowledge on.'),
    ('धनिष्ठा: लय और संगीत की समझ वाले, समृद्धि बनाने वाले, और समूह में चमकने वाले।', 'Dhanishtha: with a sense of rhythm and music, a builder of wealth, and someone who shines in a group.'),
    ('शतभिषा: अपनी दुनिया में रहने वाले, इलाज और रहस्यों में रुचि वाले, और स्वतंत्र।', 'Shatabhisha: someone who lives in their own world, interested in healing and mysteries, and independent.'),
    ('पूर्वा भाद्रपद: तीव्र आदर्शवादी, दो विरोधी पक्षों वाले; बड़ा बदलाव लाने की इच्छा।', 'Purva Bhadrapada: an intense idealist with two opposite sides; you want to bring big change.'),
    ('उत्तरा भाद्रपद: गहरे, शांत और संयमी; भीतर की समझ वाले।', 'Uttara Bhadrapada: deep, calm and restrained; someone with inner wisdom.'),
    ('रेवती: कोमल, रक्षा करने वाले और यात्रा में मार्गदर्शक; दूसरों की देखभाल करने वाले।', 'Revati: gentle, protective and a guide on journeys; someone who looks after others.')]

# ---------------------------------------------------------------- planets as periods of life
PLANET_ROLE = {'Sun': ('आत्मविश्वास, पद, पिता, सरकार और अपनी पहचान', 'confidence, position, father, government and identity'),
               'Moon': ('मन, माँ, घर, भावनाएँ और लोग', 'the mind, mother, home, feelings and the public'),
               'Mars': ('ऊर्जा, साहस, ज़मीन, भाई-बहन और प्रतियोगिता', 'energy, courage, land, siblings and competition'),
               'Mercury': ('बुद्धि, पढ़ाई, बातचीत, व्यापार और हिसाब', 'intelligence, study, communication, trade and accounts'),
               'Jupiter': ('ज्ञान, गुरु, संतान, धन और धर्म', 'knowledge, teachers, children, wealth and faith'),
               'Venus': ('प्रेम, विवाह, आराम, कला और वाहन', 'love, marriage, comfort, art and vehicles'),
               'Saturn': ('मेहनत, ज़िम्मेदारी, देरी, अनुशासन और लंबे समय का निर्माण', 'hard work, responsibility, delay, discipline and long-term building'),
               'Rahu': ('बड़ी इच्छा, अचानक बदलाव, विदेश, तकनीक और भ्रम', 'big ambition, sudden change, foreign links, technology and confusion'),
               'Ketu': ('अलगाव, खोज, आध्यात्म, अचानक अंत और भीतर की ओर मुड़ना', 'detachment, research, the spiritual, sudden endings and turning inward')}

PERIOD_TONE = {
    'good': [('ये वर्ष आपके पक्ष में चलते हैं: प्रयास का फल मिलता है, और इस दौर में बनाई चीज़ें आगे काम आती हैं।',
              'These years run in your favour: effort is rewarded, and what you build in this stretch keeps serving you later.'),
             ('यह दौर साथ देता है: मेहनत जल्दी दिखती है, और लोग आपकी बात सुनते हैं।',
              'This stretch works with you: hard work shows sooner, and people listen to what you say.'),
             ('यह अनुकूल समय है: जो नींव अभी डालेंगे, वह लंबे समय तक टिकेगी।',
              'This is a supportive time: a foundation laid now tends to last a long while.')],
    'mixed': [('ये वर्ष मिले-जुले हैं: एक तरफ़ कुछ बनता है, दूसरी तरफ़ कुछ खिसकता है। फल इस पर टिकता है कि आप किस बात पर ध्यान देते हैं।',
               'These years are mixed: something gets built on one side while something slips on another. The result depends on what you give your attention to.'),
              ('इस दौर में अच्छे और कठिन दोनों पल आते हैं; एक-एक कदम सोचकर उठाना यहाँ सबसे काम आता है।',
               'This stretch brings both good and hard moments; taking one considered step at a time helps most here.'),
              ('यह दौर बीच का है: कुछ काम आसानी से बनते हैं, कुछ में धैर्य चाहिए।',
               'This stretch sits in the middle: some things come easily, others need patience.')],
    'hard': [('ये वर्ष भारी हैं: दबाव, देरी या नुक़सान के दौर आते हैं, और आसान रास्ता अक्सर ग़लत निकलता है। यही वर्ष सबसे गहरा सबक़ भी देते हैं।',
              'These years are heavy: phases of pressure, delay or loss come, and the easy way out often turns out to be the wrong one. These are also the years that teach the most.'),
             ('यह दौर कसौटी का है: काम धीरे बनते हैं, इसलिए बड़े दाँव से बचें और जो है उसे संभालें।',
              'This stretch tests you: things move slowly, so avoid big gambles and look after what you already have.'),
             ('इस समय बोझ अधिक रहता है; नियमित दिनचर्या और भरोसेमंद लोग इसे हल्का करते हैं।',
              'The load is heavier at this time; a steady routine and people you trust make it lighter.')]}

STAGE = [(0, 12, ('बचपन में इसका असर घर, माता-पिता और स्वास्थ्य के रास्ते महसूस होता है।', 'In childhood this is felt through home, parents and health.')),
         (12, 22, ('इस उम्र में इसका असर पढ़ाई, दोस्तों और आत्मविश्वास पर सबसे अधिक दिखता है।', 'At this age it shows most in studies, friendships and self-confidence.')),
         (22, 35, ('इस उम्र में इसका असर काम की शुरुआत, पैसे और रिश्तों पर सबसे अधिक पड़ता है।', 'At this age it lands most on starting work, money and relationships.')),
         (35, 50, ('इस उम्र में इसका असर करियर की ऊँचाई, परिवार की ज़िम्मेदारी और स्वास्थ्य की पहली चेतावनियों पर पड़ता है।', 'At this age it lands on how high your career goes, family duties, and the first warnings from your health.')),
         (50, 65, ('इस उम्र में इसका असर संचय, संतान के जीवन और शरीर की देखभाल पर पड़ता है।', 'At this age it lands on what you have saved, your children\'s lives and the care of your body.')),
         (65, 200, ('इस उम्र में इसका असर स्वास्थ्य, मन की शांति और परिवार से रिश्ते पर पड़ता है।', 'At this age it lands on health, peace of mind and your bond with family.'))]

# ---------------------------------------------------------------- life areas: the question, the plain answer, what helps
# key: (question, houses, natural planet, noun used inside LINK/OCC sentences)
AREAS = {
    'mind': (('मेरा मन कैसा है, और मुझे क्या परेशान करता है?', 'What is my mind like, and what troubles it?'), (4,), 'Moon', ('मन की शांति', 'your peace of mind')),
    'family': (('मेरा जन्म किस परिवार में हुआ, और माता-पिता व भाई-बहन से रिश्ता कैसा है?', 'What family was I born into, and how do I stand with my parents and siblings?'), (9, 4, 3), 'Sun', ('परिवार', 'your family')),
    'education': (('मेरी पढ़ाई कैसी रहती है, और मेरे सीखने का सबसे अच्छा तरीक़ा क्या है?', 'How do my studies go, and how do I learn best?'), (5, 4), 'Mercury', ('पढ़ाई', 'your education')),
    'career': (('मेरे लिए कौन-सा काम सही है, और करियर कब बढ़ता है?', 'Which work is right for me, and when does my career grow?'), (10,), 'Saturn', ('करियर', 'your career')),
    'money': (('पैसा कैसे आता है, कैसे जाता है, और क्या टिकता है?', 'How does money come, how does it leave, and what stays?'), (2, 11), 'Jupiter', ('धन', 'your money')),
    'marriage': (('मेरा जीवनसाथी और विवाह कैसा होगा?', 'What will my partner and marriage be like?'), (7,), 'Venus', ('विवाह', 'your marriage')),
    'children': (('संतान का सुख कैसा है?', 'What does the chart say about children?'), (5,), 'Jupiter', ('संतान', 'the matter of children')),
    'health': (('मेरा स्वास्थ्य कैसा है, और किस बात का ध्यान रखूँ?', 'How is my health, and what should I watch?'), (1, 6, 8), 'Sun', ('स्वास्थ्य', 'your health')),
    'home': (('घर, ज़मीन और वाहन का सुख कैसा है?', 'What about home, land and vehicles?'), (4,), 'Mars', ('घर-संपत्ति', 'your home life')),
    'conflict': (('मेरे विरोधी, कर्ज़ और झगड़े कैसे हैं?', 'What about rivals, debts and disputes?'), (6,), 'Mars', ('विवाद-कर्ज़', 'the matter of rivals and debts')),
    'foreign': (('क्या घर से दूर या विदेश में रहना लिखा है?', 'Will I live away from home or abroad?'), (12, 9), 'Rahu', ('विदेश-यात्रा', 'life away from home')),
    'faith': (('मेरा भाग्य, विश्वास और भीतर की शांति कैसी है?', 'What about luck, faith and inner peace?'), (9, 12), 'Jupiter', ('भाग्य-धर्म', 'your fortune')),
}
AREA_ORDER = ['mind', 'family', 'education', 'career', 'money', 'marriage', 'children', 'health', 'home', 'conflict', 'foreign', 'faith']

# Opening answer of each chapter, by how the chart leans (0 = it supports, 1 = it is divided, 2 = it is against).
ANSWER = {
    'mind': [('आपका मन भीतर से मज़बूत है: दबाव आता है, पर यह संभल जाता है। आपकी मानसिक शांति ज़्यादातर आपके अपने हाथ में है।', 'Your mind is strong at its core: pressure comes, but it recovers. Your peace of mind is mostly in your own hands.'),
             ('आपका मन संवेदनशील है: अच्छे समय में शांत और साफ़, पर दबाव में जल्दी डगमगाता है। इसे नियमित देखभाल चाहिए, जैसे शरीर को।', 'Your mind is sensitive: calm and clear in good times, but it wobbles quickly under pressure. It needs regular care, the way a body does.'),
             ('आपका मन आपकी कुंडली का सबसे भारी हिस्सा है: चिंता, उदासी या बेचैनी के दौर आते हैं, और आपको इसके लिए जान-बूझकर सहारा बनाना होगा। यह कमज़ोरी नहीं, ज़िम्मेदारी है।', 'Your mind carries the heaviest load in your chart: phases of worry, low mood or restlessness come, and you will need to build support for it deliberately. That is not weakness; it is a responsibility.')],
    'family': [('आपका परिवार आपकी जड़ है: माता-पिता से सहारा मिलता है और घर से आप ताक़त लेकर निकलते हैं।', 'Your family is your root: your parents support you and you draw strength from home.'),
               ('परिवार में अपनापन भी है और खिंचाव भी: कुछ रिश्ते सहारा देते हैं, कुछ में दूरी या ज़िम्मेदारी का बोझ रहता है।', 'There is both warmth and strain in your family: some bonds hold you up, others carry distance or a weight of duty.'),
               ('परिवार आपके लिए आसान विषय नहीं है: किसी माता-पिता या भाई-बहन से दूरी, झगड़ा या कमी महसूस होती है, और आपको अपना सहारा ख़ुद बनाना पड़ता है।', 'Family is not an easy subject for you: there is distance, conflict or a gap with a parent or sibling, and you have to build your own support.')],
    'education': [('पढ़ाई आपकी ताक़त है: समझ तेज़ है, और सही विषय मिलने पर आप उसमें आगे निकल जाते हैं।', 'Learning is a strength: your understanding is quick, and with the right subject you move ahead of others.'),
                  ('पढ़ाई ठीक चलती है पर एकसार नहीं: कुछ वर्षों में मन लगता है, कुछ में टूटता है। विषय का चुनाव सबसे अहम है।', 'Studies go reasonably but not evenly: some years your mind is in it, some years it breaks off. Choosing the subject matters most.'),
                  ('पढ़ाई में रुकावट या बीच में बदलाव की संभावना है: ध्यान भटकता है या हालात साथ नहीं देते। आपकी असली सीख किताब से अधिक अनुभव से आती है।', 'There is a real chance of breaks or changes in your education: focus wanders or circumstances do not help. Your real learning comes more from experience than from books.')],
    'career': [('करियर आपकी कुंडली का मज़बूत हिस्सा है: आप ऊपर जाने के लिए बने हैं, और सही समय पर बड़ा क़दम उठाने से पद और पहचान दोनों मिलते हैं।', 'Career is one of the solid parts of your chart: you are built to rise, and taking the big step at the right time brings both position and recognition.'),
               ('करियर धीरे-धीरे बनता है: ऊपर-नीचे के दौर आते हैं, पर टिके रहने पर अच्छी जगह पहुँचते हैं। जल्दी-जल्दी बदलाव इसे नुक़सान पहुँचाता है।', 'Your career builds slowly: there are ups and downs, but staying the course gets you to a good place. Changing too often is what damages it.'),
               ('करियर में संघर्ष साफ़ दिखता है: रुकावट, बदलाव या मेहनत के बराबर पहचान न मिलना। आपको एक हुनर में गहराई और धैर्य से अपनी जगह बनानी होगी।', 'Struggle shows plainly in your career: blocks, changes, or recognition that does not match the effort. You will have to make your place through depth in one skill and patience.')],
    'money': [('पैसा आपकी कुंडली में अच्छी तरह आता है: कमाई के रास्ते बनते हैं और सही आदतों से धन टिकता भी है।', 'Money comes well in your chart: ways of earning open up, and with the right habits it also stays.'),
              ('पैसा आता है पर ठहरता कम है: कमाई ठीक रहती है, पर ख़र्च, परिवार या अचानक ज़रूरतें इसे खा जाती हैं। बचत आपकी आदत से बनेगी, भाग्य से नहीं।', 'Money comes, but it does not sit still: earning is fair, but spending, family needs or sudden demands eat into it. Savings will come from habit, not luck.'),
              ('पैसे में खिंचाव साफ़ है: कमाई में रुकावट, कर्ज़ या भरोसे में नुक़सान के दौर आते हैं। धन धीरे-धीरे और सावधानी से ही बनेगा।', 'Strain on money is plain: there are phases of blocked income, debt or losses through trusting wrongly. Wealth will build only slowly and carefully.')],
    'marriage': [('विवाह आपकी कुंडली में सहारा देने वाला है: साथी समझदार मिलता है और रिश्ता समय के साथ गहराता है।', 'Marriage is supportive in your chart: the partner is sensible, and the bond deepens with time.'),
                 ('विवाह होगा और टिकेगा, पर मेहनत माँगेगा: देरी, मतभेद या दूरी के दौर आते हैं, और दोनों को झुकना सीखना होगा।', 'Marriage will happen and last, but it asks for work: phases of delay, disagreement or distance come, and both of you will need to learn to bend.'),
                 ('विवाह आपकी कुंडली का कठिन हिस्सा है: देरी, तनाव या टूटने का ख़तरा साफ़ है। जल्दबाज़ी में चुनाव सबसे बड़ी ग़लती होगी; मिलान और समझ दोनों ज़रूरी हैं।', 'Marriage is a hard part of your chart: the risk of delay, strain or a break is plain. A rushed choice would be the biggest mistake; matching and understanding both matter.')],
    'children': [('संतान का सुख कुंडली में साफ़ है: बच्चे आपके जीवन में ख़ुशी और गर्व लाते हैं।', 'The chart clearly promises joy from children: they bring happiness and pride into your life.'),
                 ('संतान का सुख है, पर देरी या चिंता के साथ: बच्चों के स्वास्थ्य, पढ़ाई या दूरी को लेकर मन लगा रहता है।', 'Children are promised, but with delay or worry: their health, studies or distance keep your mind occupied.'),
                 ('संतान के मामले में देरी या कठिनाई साफ़ दिखती है: यह सही समय पर डॉक्टर की सलाह और धैर्य का विषय है, और कुंडली दरवाज़ा पूरी तरह बंद नहीं करती।', 'Delay or difficulty with children shows plainly: it is a matter for timely medical advice and patience, and the chart does not close the door completely.')],
    'health': [('आपका शरीर मज़बूत है और जल्दी ठीक होता है: बड़ी बीमारियाँ कम हैं, बस आदतें ठीक रखनी होंगी।', 'Your body is strong and recovers quickly: serious illness is unlikely; your habits are what need keeping in order.'),
               ('आपका स्वास्थ्य सामान्य है पर कुछ कमज़ोर कड़ियाँ हैं: जिन अंगों का नीचे ज़िक्र है वे बार-बार परेशान कर सकते हैं, इसलिए समय पर जाँच ज़रूरी है।', 'Your health is average, with a few weak links: the parts of the body named below can trouble you repeatedly, so timely check-ups matter.'),
               ('स्वास्थ्य पर आपको सबसे अधिक ध्यान देना होगा: लंबी चलने वाली या बार-बार लौटने वाली परेशानी की संभावना है। रोकथाम आपके लिए इलाज से बेहतर है।', 'Health needs more of your attention than anything else: there is a chance of long-running or recurring trouble. For you, prevention works better than cure.')],
    'home': [('घर और संपत्ति का सुख अच्छा है: अपना घर बनता है और घर से मन को सुकून मिलता है।', 'Home and property are well supported: a home of your own comes, and home gives you peace.'),
             ('घर-संपत्ति मिलती है पर देर से या मेहनत से: घर बदलने, किराये या क़ानूनी काग़ज़ के झंझट बीच में आ सकते हैं।', 'Home and property come, but late or with effort: moves, renting or legal paperwork may get in the way.'),
             ('घर और संपत्ति में खिंचाव है: घर से दूरी, घर में अशांति, या ज़मीन-जायदाद के विवाद की संभावना है। काग़ज़ पक्के किए बिना कुछ न ख़रीदें।', 'There is strain around home and property: distance from home, unrest at home, or disputes over land are possible. Buy nothing without clean paperwork.')],
    'conflict': [('विरोधियों पर आप भारी पड़ते हैं: प्रतियोगिता, मुक़दमे और कर्ज़ में आप अंत में जीतते या उबरते हैं।', 'You have the upper hand over rivals: in competition, court cases and debt you win or recover in the end.'),
                 ('विवाद और कर्ज़ बीच-बीच में आते हैं: ये संभल जाते हैं, पर समय, पैसा और मन की शांति लेते हैं।', 'Disputes and debts come now and then: they can be handled, but they cost time, money and peace of mind.'),
                 ('विवाद, कर्ज़ या छिपे विरोधी आपकी कुंडली में साफ़ हैं: इनसे बचाव ही सबसे अच्छा इलाज है। हर लेन-देन लिखित में रखें।', 'Disputes, debt or hidden opponents show plainly in your chart: avoiding them is the best cure. Keep every transaction in writing.')],
    'foreign': [('घर से दूर जाना आपके लिए लाभ का रास्ता है: दूसरे शहर या विदेश में काम और पहचान बनती है।', 'Going away from home is a path of gain for you: work and recognition grow in another city or abroad.'),
                ('यात्रा और दूरी जीवन में आती है, पर टिकाऊ बसाव निश्चित नहीं: कुछ वर्ष बाहर, फिर लौटना भी संभव है।', 'Travel and distance come into your life, but a permanent move is not certain: some years away and a return are both possible.'),
                ('विदेश या दूर जाना आपके लिए आसान नहीं: रुकावट, ख़र्च या वहाँ अकेलापन आता है। जड़ से जुड़े रहकर बढ़ना आपके लिए अधिक सुरक्षित है।', 'Moving abroad or far away does not come easily: there are blocks, costs or loneliness there. Growing while staying near your roots is safer for you.')],
    'faith': [('भाग्य आपके साथ चलता है: सही समय पर मदद आती है, और विश्वास आपको टिकाए रखता है।', 'Luck walks with you: help comes at the right time, and faith keeps you steady.'),
              ('भाग्य साथ देता है, पर देर से: पहले मेहनत, फिर फल। विश्वास के दौर भी आते हैं और सवालों के भी।', 'Luck helps, but late: effort first, reward after. There are phases of faith and phases of doubt.'),
              ('भाग्य पर भरोसा करके बैठना आपके लिए काम नहीं करता: जो मिलता है वह अपने प्रयास से। भीतर की शांति आपको जान-बूझकर ढूँढनी होगी।', 'Sitting back and trusting luck does not work for you: what you get comes from your own effort. Inner peace is something you will have to seek deliberately.')],
}

HELP = {
    'mind': ('रोज़ एक ही समय पर सोना-जागना, सुबह थोड़ी धूप और टहलना, और किसी एक भरोसेमंद व्यक्ति से मन की बात कहना आपकी सबसे बड़ी दवा है। रात में फ़ोन और अकेले में देर तक सोचते रहने से बचें। अगर उदासी दो हफ़्ते से अधिक टिके, तो डॉक्टर से बात करें।',
             'Sleeping and waking at the same time every day, some morning sun and a walk, and telling one trusted person what is on your mind are your best medicine. Avoid the phone at night and long brooding alone. If low mood lasts more than two weeks, talk to a doctor.'),
    'family': ('माता-पिता से बात करने का एक नियमित समय रखें, पुरानी शिकायतें बार-बार न दोहराएँ, और भाई-बहन से पैसे का लेन-देन लिखित में रखें।',
               'Keep a regular time to speak with your parents, do not keep repeating old complaints, and keep money dealings with siblings in writing.'),
    'education': ('एक विषय चुनकर उसमें गहराई तक जाइए, पढ़ा हुआ किसी को समझाकर देखिए, और जिन वर्षों में मन टूटे उनमें पढ़ाई छोड़ने के बजाय गति धीमी कीजिए।',
                  'Choose one subject and go deep, test what you learn by explaining it to someone, and in the years when your mind breaks off, slow down rather than quit.'),
    'career': ('एक हुनर में ऐसे गहरे जाइए कि लोग उसके लिए आपको ढूँढें; बदलाव या पदोन्नति की कोशिश अच्छे दौर में कीजिए; कठिन दौर में ग़ुस्से में नौकरी मत छोड़िए; और अपने संपर्क गरम रखिए।',
               'Go so deep into one skill that people look for you because of it; try for a change or promotion in a good stretch; never quit in anger during a hard stretch; and keep your contacts warm.'),
    'money': ('हर महीने कमाई का एक तय हिस्सा पहले बचाइए; सबसे महँगा कर्ज़ पहले चुकाइए; बिना काग़ज़ के उधार मत दीजिए; किसी के कर्ज़ की गारंटी मत लीजिए; और जल्दी अमीर बनाने वाली योजनाओं से दूर रहिए।',
              'Save a fixed share of income first every month; clear the most expensive debt first; never lend without paperwork; never stand guarantee for anyone\'s loan; and stay away from get-rich-quick schemes.'),
    'marriage': ('रिश्ते की शुरुआत में ही उम्मीदें साफ़ बोल दीजिए; विवाह से पहले व्यक्ति का स्वभाव, परिवार और पैसे की आदतें जान लीजिए; झगड़ा उसी दिन सुलझाइए; और तीसरे व्यक्ति को बीच में मत लाइए।',
                 'Say your expectations plainly at the start; before marriage, really learn the person\'s nature, family and money habits; settle a quarrel the same day; and never bring a third person into it.'),
    'children': ('सही समय पर डॉक्टर की सलाह लीजिए, बच्चों को अपनी अधूरी इच्छाओं का बोझ मत बनाइए, और उनसे रोज़ बात करने का समय रखिए।',
                 'Take medical advice in good time, do not load your children with your own unfinished wishes, and keep a daily time to talk with them.'),
    'health': ('साल में एक बार पूरी जाँच, रोज़ टहलना, समय पर खाना और नींद, और नीचे बताए अंगों पर विशेष ध्यान। छोटी परेशानी को टालते न जाएँ।',
               'A full check-up once a year, a daily walk, regular meals and sleep, and special care for the parts of the body named here. Do not keep putting off small complaints.'),
    'home': ('घर या ज़मीन ख़रीदने से पहले काग़ज़ पूरी तरह जाँचिए, घर के बड़ों से सलाह लीजिए, और अपनी पहुँच से बड़ा कर्ज़ लेकर घर मत ख़रीदिए।',
             'Check the papers fully before buying a home or land, take advice from the elders of the house, and do not buy with a loan bigger than you can carry.'),
    'conflict': ('हर लेन-देन लिखित रखें, बहस को अदालत तक जाने से पहले बातचीत से सुलझाएँ, और जिन पर पूरा भरोसा नहीं उनसे राज़ न बाँटें।',
                 'Keep every deal in writing, settle arguments by talking before they reach court, and do not share secrets with people you do not fully trust.'),
    'foreign': ('बाहर जाने से पहले काग़ज़, नौकरी और रहने की व्यवस्था पक्की कीजिए; और जहाँ भी रहें, घर-परिवार से नियमित संपर्क रखिए।',
                'Before moving, settle the paperwork, the job and the place to stay; and wherever you live, keep in regular touch with home.'),
    'faith': ('रोज़ कुछ मिनट शांत बैठिए, किसी गुरु या बड़े का आदर कीजिए, और बिना दिखावे के दान या सेवा का एक नियमित काम रखिए।',
              'Sit quietly for a few minutes each day, respect a teacher or elder, and keep one regular act of giving or service, done without show.'),
}

# ---------------------------------------------------------------- portraits
PARTNER_SIGN = [('तेज़, ऊर्जावान और अपनी बात पर अड़ने वाला', 'quick, energetic and firm about their own way'), ('स्थिर, आराम-पसंद और भरोसेमंद', 'steady, comfort-loving and dependable'),
                ('बातूनी, चतुर और चंचल', 'talkative, clever and restless'), ('भावुक, घर-प्रेमी और रक्षा करने वाला', 'emotional, home-loving and protective'),
                ('स्वाभिमानी, उदार और ध्यान चाहने वाला', 'proud, generous and wanting attention'), ('व्यावहारिक, सलीक़ेदार और कमियाँ निकालने वाला', 'practical, orderly and quick to find faults'),
                ('सुंदर, मिलनसार और संतुलित', 'good-looking, sociable and balanced'), ('गहरा, तीव्र और अपनी बातें छिपाकर रखने वाला', 'deep, intense and private'),
                ('खुला, सिद्धांतवादी और घूमने-पढ़ने का शौक़ीन', 'open, principled and fond of travel and learning'), ('गंभीर, मेहनती और ज़िम्मेदार', 'serious, hard-working and responsible'),
                ('अलग सोच वाला, मित्रवत और स्वतंत्र', 'unconventional, friendly and independent'), ('कोमल, दयालु और कल्पनाशील', 'gentle, kind and imaginative')]
PARTNER_PL = {'Sun': ('साथी में अधिकार और अहं दोनों होंगे; अच्छे परिवार या पद से जुड़ा हो सकता है।', 'The partner will have authority and ego in equal measure; they may come from a good family or hold a position.'),
              'Moon': ('साथी भावुक और देखभाल करने वाला होगा, पर मूड बदलते रहेंगे।', 'The partner will be caring and emotional, with changing moods.'),
              'Mars': ('साथी में जोश और ग़ुस्सा दोनों होंगे; रिश्ते में गरमी और बहस रहेगी, और धैर्य दोनों तरफ़ से चाहिए।', 'The partner will have both drive and temper; the relationship runs hot, with arguments, and patience is needed on both sides.'),
              'Mercury': ('साथी समझदार, बातूनी और व्यापार-बुद्धि वाला होगा; उम्र में कम या स्वभाव में युवा।', 'The partner will be sensible, talkative and business-minded; younger, or young in nature.'),
              'Jupiter': ('साथी समझदार, धार्मिक या पढ़ा-लिखा होगा, और सही सलाह देगा। यह विवाह की सबसे अच्छी रक्षा है।', 'The partner will be wise, religious or well educated, and will give good advice. This is the best protection a marriage can have.'),
              'Venus': ('साथी आकर्षक और कला-प्रेमी होगा; रिश्ते में प्यार और आराम रहेगा, पर ख़र्च भी।', 'The partner will be attractive and fond of art; the relationship has love and comfort, and spending too.'),
              'Saturn': ('साथी गंभीर, ज़िम्मेदार या उम्र में बड़ा होगा; विवाह देर से होता है और प्यार धीरे गरम होता है, पर टिकता है। ठंडापन और कर्तव्य शिकायत बन सकते हैं।', 'The partner will be serious, responsible or older; marriage comes late and warmth grows slowly, but it lasts. Coldness and duty can become the complaint.'),
              'Rahu': ('साथी अलग पृष्ठभूमि, जाति या देश से हो सकता है, या रिश्ता असामान्य ढंग से बने। उम्मीदें बहुत ऊँची रहती हैं; ग़लतफ़हमी और भरोसे की परीक्षा होती है।', 'The partner may come from a different background, community or country, or the match may form in an unusual way. Expectations run very high; misunderstanding and trust get tested.'),
              'Ketu': ('रिश्ते में एक दूरी या उदासीनता रह सकती है; साथी आध्यात्मिक या अपने में रहने वाला हो सकता है। अलगाव के दौर आ सकते हैं।', 'There can be a distance or coolness in the relationship; the partner may be spiritual or self-contained. Phases of separation can come.')}
MEET = {1: ('अपनी पसंद से या अपने ही दायरे में', 'by your own choice or within your own circle'), 2: ('परिवार के माध्यम से', 'through the family'),
        3: ('भाई-बहन, पड़ोस, लिखने-बोलने के काम या छोटी यात्रा के माध्यम से', 'through siblings, neighbours, writing or short trips'), 4: ('घर के पास, माँ या रिश्तेदारों के माध्यम से', 'near home, through your mother or relatives'),
        5: ('प्रेम, पढ़ाई या किसी रचनात्मक रुचि के माध्यम से', 'through romance, studies or a creative interest'), 6: ('काम की जगह पर, कभी किसी कठिन हालात के बीच', 'at work, sometimes in the middle of a difficult situation'),
        7: ('लोगों से लेन-देन या व्यापार के माध्यम से', 'through public dealings or business'), 8: ('अचानक, या किसी असामान्य परिस्थिति में', 'suddenly, or in unusual circumstances'),
        9: ('गुरु, पिता, धर्म या लंबी यात्रा के माध्यम से', 'through a teacher, your father, religion or a long journey'), 10: ('काम या करियर के माध्यम से', 'through work or your career'),
        11: ('मित्रों या सामाजिक दायरे के माध्यम से', 'through friends or your social circle'), 12: ('घर से दूर, विदेश या किसी दूर की जगह पर', 'far from home, abroad or in a distant place')}

FIELDS = {'Sun': ('सरकार, प्रशासन, राजनीति, चिकित्सा या कोई भी पद जहाँ आप ज़िम्मेदार हों', 'government, administration, politics, medicine, or any post where you are in charge'),
          'Moon': ('जनता से जुड़ा काम, देखभाल, नर्सिंग, खान-पान, होटल, पानी या यात्रा से जुड़ा काम', 'work with the public, care-giving, nursing, food, hospitality, water or travel'),
          'Mars': ('इंजीनियरिंग, पुलिस, सेना, खेल, सर्जरी, ज़मीन-जायदाद या मशीनों का काम', 'engineering, police, the armed forces, sport, surgery, real estate or machinery'),
          'Mercury': ('व्यापार, हिसाब-किताब, लेखन, मीडिया, आईटी, पढ़ाना या सलाह का काम', 'trade, accounts, writing, media, IT, teaching or consulting'),
          'Jupiter': ('शिक्षा, क़ानून, बैंकिंग, वित्त, सलाह, धर्म या मार्गदर्शन का काम', 'teaching, law, banking, finance, advisory work, religion or guidance'),
          'Venus': ('कला, डिज़ाइन, फ़ैशन, सौंदर्य, मनोरंजन, होटल, वाहन या विलासिता की चीज़ों का काम', 'art, design, fashion, beauty, entertainment, hospitality, vehicles or luxury goods'),
          'Saturn': ('बड़े संगठन, निर्माण, खनन, मज़दूरों से जुड़ा काम, क़ानून, सरकारी सेवा या लंबी मेहनत वाले पेशे', 'large organisations, construction, mining, labour, law, public service or any slow, long-haul profession'),
          'Rahu': ('तकनीक, विदेश से जुड़ा काम, आयात-निर्यात, राजनीति, मीडिया या कोई नया, असामान्य क्षेत्र', 'technology, work with foreign links, import-export, politics, media or any new, unusual field'),
          'Ketu': ('शोध, कंप्यूटर कोड, चिकित्सा, आध्यात्म, ज्योतिष या कोई बहुत विशेष, एकांत वाला हुनर', 'research, code, medicine, the spiritual, astrology or any highly specialised, solitary skill')}

BODY = [('सिर, चेहरा और आँखें', 'the head, face and eyes'), ('गला, गर्दन और मुँह', 'the throat, neck and mouth'), ('कंधे, हाथ, फेफड़े और नसें', 'the shoulders, arms, lungs and nerves'),
        ('छाती, पेट और पाचन', 'the chest, stomach and digestion'), ('दिल, पीठ और रीढ़', 'the heart, back and spine'), ('आँतें और पाचन-तंत्र', 'the intestines and digestive system'),
        ('कमर, गुर्दे और मूत्राशय', 'the lower back, kidneys and bladder'), ('जननांग, मूत्र-तंत्र और मलाशय', 'the reproductive and urinary organs and the rectum'),
        ('जाँघ, कूल्हे और लिवर', 'the thighs, hips and liver'), ('घुटने, हड्डियाँ, जोड़ और त्वचा', 'the knees, bones, joints and skin'),
        ('पिंडलियाँ, टखने और रक्त-संचार', 'the calves, ankles and circulation'), ('पैर, नींद और रोग-प्रतिरोधक शक्ति', 'the feet, sleep and immunity')]
HEALTH_PL = {'Sun': ('गर्मी, ब्लड-प्रेशर, दिल और आँखें', 'heat, blood pressure, the heart and the eyes'), 'Moon': ('पानी, कफ़, नींद और मन का असर शरीर पर', 'fluids, colds, sleep and the mind\'s effect on the body'),
             'Mars': ('चोट, कटना, बुख़ार, सूजन और ऑपरेशन', 'injuries, cuts, fever, inflammation and surgery'), 'Mercury': ('नसें, त्वचा, साँस और चिंता से जुड़ी परेशानी', 'nerves, skin, breathing and worry-driven complaints'),
             'Jupiter': ('लिवर, चर्बी, शुगर और ज़्यादा खाने से जुड़ी परेशानी', 'the liver, fat, blood sugar and over-eating'), 'Venus': ('गुर्दे, हार्मोन, शुगर और विलासिता से जुड़ी आदतें', 'the kidneys, hormones, blood sugar and indulgent habits'),
             'Saturn': ('जोड़ों का दर्द, हड्डियाँ, पुरानी थकान और लंबी चलने वाली बीमारी', 'joint pain, bones, chronic fatigue and long-running illness'), 'Rahu': ('ऐसी बीमारी जो पकड़ में देर से आए, एलर्जी, नशा या ज़हर का असर', 'illness that is hard to diagnose, allergies, addiction or toxins'),
             'Ketu': ('अचानक की परेशानी, संक्रमण, ऑपरेशन और छिपे कारणों वाले रोग', 'sudden complaints, infections, surgery and illness with hidden causes')}

# ---------------------------------------------------------------- the dated past and the windows ahead
KIND = {'marriage': ('विवाह या कोई गंभीर रिश्ता', 'a marriage or a serious relationship'), 'job': ('काम या करियर में बदलाव', 'a change in work or career'),
        'child': ('संतान या संतान की इच्छा से जुड़ी घटना', 'an event around children or the wish for a child'), 'property': ('घर, ज़मीन या वाहन', 'a home, land or a vehicle'),
        'move': ('शहर बदलना या विदेश में समय', 'a change of city or time spent abroad'), 'education': ('पढ़ाई का कोई बड़ा मोड़', 'a turning point in studies'),
        'father': ('पिता या पिता के पक्ष से जुड़ी घटना', 'an event involving your father or his side of the family'), 'mother': ('माँ या माँ के पक्ष से जुड़ी घटना', 'an event involving your mother or her side of the family'),
        'siblings': ('भाई-बहन से जुड़ी घटना', 'an event involving your brothers or sisters'), 'children': ('संतान से जुड़ी घटना', 'an event involving your children'),
        'income': ('आमदनी में बढ़त', 'a rise in income'), 'lean': ('तंगी, दबाव या नुक़सान का दौर', 'a stretch of strain, pressure or loss'), 'health': ('स्वास्थ्य पर ध्यान देने का समय', 'a time to look after your health')}
AREA_KINDS = {'marriage': ('marriage',), 'career': ('job',), 'children': ('child', 'children'), 'home': ('property', 'mother'), 'foreign': ('move',),
              'education': ('education',), 'family': ('father', 'mother', 'siblings'), 'money': ('income', 'lean'), 'health': ('health',)}

SATURN_PHASE = {11: ('साढ़ेसाती शुरू होती है (पहला ढाई साल): ख़र्च, नींद और मन पर बोझ बढ़ता है; बड़े जोखिम टालें।', 'the first stretch of Saturn\'s seven-and-a-half-year test (sade sati) begins: spending, sleep and the mind come under strain; avoid big risks'),
                0: ('साढ़ेसाती का बीच का और सबसे भारी हिस्सा चल रहा है: शरीर, मन और प्रतिष्ठा पर दबाव; हर क़दम धीरे और सोचकर।', 'the middle and heaviest stretch of Saturn\'s seven-and-a-half-year test (sade sati) is running: pressure on body, mind and standing; take every step slowly'),
                1: ('साढ़ेसाती का अंतिम हिस्सा चल रहा है: पैसे और परिवार पर बोझ, पर दबाव अब उतरने लगा है।', 'the last stretch of Saturn\'s seven-and-a-half-year test (sade sati) is running: strain on money and family, but the pressure is lifting'),
                7: ('शनि आपकी चंद्र राशि से आठवें घर से गुज़र रहा है: अचानक रुकावट, स्वास्थ्य और छिपी परेशानियाँ; जोखिम और नया कर्ज़ टालें।', 'Saturn is crossing the eighth place from your Moon: sudden blocks, health and hidden troubles; avoid risks and new debt'),
                3: ('शनि आपकी चंद्र राशि से चौथे घर से गुज़र रहा है: घर, माँ और मन की शांति पर दबाव; घर या वाहन के बड़े फ़ैसले सोचकर लें।', 'Saturn is crossing the fourth place from your Moon: pressure on home, mother and peace of mind; think hard before big home or vehicle decisions')}

REMEDY = {'Sun': ('सूर्योदय के समय सूर्य को जल अर्पित करें, पिता या बड़ों का आदर करें, और समय के पाबंद रहें।', 'Offer water to the rising Sun, respect your father and elders, and be punctual.'),
          'Moon': ('सोमवार को दूध या चावल दान करें, माँ से रोज़ बात करें, और रात को फ़ोन से दूर रहें।', 'Give milk or rice on Mondays, speak with your mother daily, and keep away from the phone at night.'),
          'Mars': ('मंगलवार को हनुमान चालीसा पढ़ें, नियमित व्यायाम करें, और ग़ुस्से में कोई फ़ैसला न लें।', 'Read the Hanuman Chalisa on Tuesdays, exercise regularly, and make no decision in anger.'),
          'Mercury': ('बुधवार को हरी सब्ज़ी या मूँग दान करें, रोज़ कुछ पढ़ें-लिखें, और अपना वचन निभाएँ।', 'Give green vegetables or moong on Wednesdays, read or write something daily, and keep your word.'),
          'Jupiter': ('गुरुवार को पीली चीज़ या पढ़ाई का सामान दान करें, किसी गुरु का आदर करें, और किसी को मुफ़्त में कुछ सिखाएँ।', 'Give something yellow or study material on Thursdays, honour a teacher, and teach someone something for free.'),
          'Venus': ('शुक्रवार को सफ़ेद मिठाई दान करें, जीवनसाथी या घर की स्त्रियों का आदर करें, और घर साफ़-सुंदर रखें।', 'Give white sweets on Fridays, respect your partner and the women of the house, and keep your home clean and pleasant.'),
          'Saturn': ('शनिवार को सरसों का तेल या काली उड़द दान करें, मज़दूरों और बुज़ुर्गों की मदद करें, और ईमानदार रहें।', 'Give mustard oil or black urad on Saturdays, help workers and the elderly, and stay honest.'),
          'Rahu': ('शनिवार को किसी ज़रूरतमंद को भोजन दें, नशे और जल्दबाज़ी के सौदों से दूर रहें, और रोज़ कुछ मिनट ध्यान करें।', 'Feed someone in need on Saturdays, stay away from intoxicants and rushed deals, and meditate a few minutes daily.'),
          'Ketu': ('किसी पशु, विशेषकर कुत्ते, को भोजन दें, किसी आध्यात्मिक अभ्यास में नियमित रहें, और अधूरे काम पूरे करें।', 'Feed an animal, especially a dog, keep a regular spiritual practice, and finish what you leave half-done.')}

# Planets that sit with the Moon (same sign), as they colour the mind.
MOON_WITH = {'Sun': ('सूर्य आपके चंद्रमा के साथ है: मन में स्वाभिमान और इच्छाशक्ति है, पर अहं को चोट जल्दी लगती है।', 'The Sun sits with your Moon: the mind has pride and willpower, but its ego bruises easily.'),
             'Mars': ('मंगल आपके चंद्रमा के साथ है: मन में जोश और हिम्मत है, पर ग़ुस्सा जल्दी चढ़ता है और जल्दबाज़ी होती है।', 'Mars sits with your Moon: the mind has drive and nerve, but temper rises fast and haste follows.'),
             'Mercury': ('बुध आपके चंद्रमा के साथ है: मन तेज़ और तर्क वाला है, पर ज़रूरत से ज़्यादा सोचता है।', 'Mercury sits with your Moon: the mind is quick and logical, but it overthinks.'),
             'Jupiter': ('गुरु आपके चंद्रमा के साथ है: यह मन की सबसे बड़ी रक्षा है; आप कठिन समय में भी आशा और समझ नहीं छोड़ते।', 'Jupiter sits with your Moon: this is the mind\'s best protection; even in hard times you keep hope and good sense.'),
             'Venus': ('शुक्र आपके चंद्रमा के साथ है: मन कोमल, कलात्मक और प्रेम चाहने वाला है।', 'Venus sits with your Moon: the mind is soft, artistic and wants affection.'),
             'Saturn': ('शनि आपके चंद्रमा के साथ है: मन गंभीर और ज़िम्मेदार है, पर इस पर उदासी, डर और अकेलेपन की परत चढ़ सकती है।', 'Saturn sits with your Moon: the mind is serious and responsible, but a layer of sadness, fear and loneliness can settle on it.'),
             'Rahu': ('राहु आपके चंद्रमा के साथ है: मन बेचैन, कल्पनाओं से भरा और कभी-कभी भ्रम या बेवजह डर में फँसने वाला है।', 'Rahu sits with your Moon: the mind is restless, full of imagination, and at times caught in confusion or fear without cause.'),
             'Ketu': ('केतु आपके चंद्रमा के साथ है: मन भीतर की ओर मुड़ा है; अचानक उदासीनता या खालीपन आ सकता है, पर गहरी अंतर्दृष्टि भी।', 'Ketu sits with your Moon: the mind turns inward; sudden detachment or emptiness can come, along with deep insight.')}


# Wordings used in turn wherever the same line would otherwise repeat in one diary.
LOOK_BACK = [('बीते समय में कुंडली ने ये समय चिह्नित किए; अगर इनमें से कुछ सच में हुआ था, तो आगे की तारीख़ों पर भरोसा बढ़ता है:',
              'Looking back, the chart marked these times; if some of them really happened, you can trust the dates ahead more:'),
             ('पिछले वर्षों में ये समय इसी विषय से जुड़े थे; इन्हें अपनी याद से मिलाकर देखिए:',
              'In past years these times were tied to this subject; check them against what you remember:'),
             ('पीछे मुड़कर देखें तो ये दौर इस विषय के लिए अहम थे; जो मेल खाएँ, वे आगे की तारीख़ों को पक्का करते हैं:',
              'Looking back, these stretches mattered for this subject; the ones that match your memory make the dates ahead firmer:')]
NO_KNOT = [('इस हिस्से में कोई गहरी गाँठ नहीं है। जो कठिनाई आती है, वह समय के दौर से आती है, कुंडली की बनावट से नहीं।',
            'There is no deep knot in this part of your chart. Whatever difficulty comes, comes from the timing of periods, not from how the chart is built.'),
           ('यहाँ कुंडली में कोई स्थायी रुकावट नहीं दिखती; जो अड़चन आए, वह किसी दौर के साथ आती और जाती है।',
            'The chart shows no lasting block here; any hurdle that comes arrives and leaves with a particular period.'),
           ('इस विषय की बनावट साफ़ है; परेशानी आए तो वह समय की होती है और समय के साथ हटती है।',
            'The make-up for this subject is clear; if trouble comes, it belongs to the timing and passes with it.')]
YEAR_FEEL = {'strong': [('यह आगे के वर्षों में आसान वर्षों में से है: जो काम टल रहे थे उन्हें इसी वर्ष आगे बढ़ाइए।', 'This is one of the easier years ahead: move forward with what you have been putting off.'),
                        ('यह वर्ष साथ देता है: नई शुरुआत और बड़े फ़ैसलों के लिए अच्छा समय है।', 'This year is on your side: a good time for fresh starts and bigger decisions.'),
                        ('यह खुला वर्ष है: रुके काम चल पड़ते हैं, इसलिए योजनाओं को अमल में लाइए।', 'This is an open year: stalled work starts moving, so put plans into action.')],
             'average': [('यह सामान्य वर्ष है: न बहुत भारी, न बहुत हल्का; नतीजा आपकी तैयारी पर टिकेगा।', 'This is an ordinary year: neither heavy nor light; the result will depend on your preparation.'),
                         ('यह संतुलित वर्ष है: स्थिर कदम और नियमित मेहनत यहाँ अच्छा फल देते हैं।', 'This is a balanced year: steady steps and regular effort pay off well here.'),
                         ('यह बीच का वर्ष है: बड़ा उतार-चढ़ाव नहीं, इसलिए धीरे-धीरे आगे बढ़ने का समय है।', 'This is a middling year: no big swings, so it is a time to move ahead gradually.')],
             'weak': [('यह भारी वर्ष है: बड़े जोखिम, नया कर्ज़ और जल्दबाज़ी के फ़ैसले टालिए, और शरीर-मन की देखभाल बढ़ाइए।', 'This is a heavier year: put off big risks, new debt and hasty decisions, and take more care of body and mind.'),
                      ('यह कसा हुआ वर्ष है: खर्च पर नज़र रखिए और बड़े बदलाव अगले अच्छे दौर तक रोकिए।', 'This is a tight year: watch spending and hold big changes until the next good stretch.'),
                      ('यह धीमा वर्ष है: धैर्य रखिए, सेहत को पहले रखिए, और नए बोझ कम लीजिए।', 'This is a slow year: be patient, put health first, and take on fewer new burdens.')]}
