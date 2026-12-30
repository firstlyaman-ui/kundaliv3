"""Reader-first, rule-based Jyotish interpretations. No numerical verdicts.

Each paragraph is chosen from a disclosed traditional chart rule, not a
prediction model. Technical evidence stays in trace; the same interpretation
is used by both books. Text tuples are always (Hindi, English).
"""
import datetime as dt

# Primary house, related houses, natural significators, optional divisional chart.
SPEC = {
    'personality': (1,(1,3,5),('Sun','Moon'),None),
    'mind': (4,(1,4,5),('Moon',),None),
    'career': (10,(2,6,10,11),('Sun','Saturn','Mercury'),10),
    'money': (2,(2,5,9,11,12),('Jupiter','Venus'),None),
    'relationships': (7,(2,7,11),('Venus',),9),
    'family': (2,(2,4,9),('Moon','Jupiter'),None),
    'education': (5,(4,5,9),('Mercury','Jupiter'),24),
    'property': (4,(2,4,11),('Mars',),4),
    'travel': (9,(3,9,12),('Jupiter',),None),
    'conflicts': (6,(3,6,8),('Mars','Saturn'),None),
    'spirituality': (9,(5,9,12),('Jupiter','Ketu'),None),
    'health': (1,(1,6,8,12),('Sun','Moon'),None),
    'children': (5,(2,5,9),('Jupiter',),7),
    'mother': (4,(2,4),('Moon',),None),
    'father': (9,(2,9),('Sun',),None),
    'siblings': (3,(3,11),('Mars',),None),
    'friends': (11,(3,7,11),('Mercury',),None),
}
ALIASES={'self':'personality','relationship':'relationships',
         'foreign':'travel','conflict':'conflicts','spirit':'spirituality',
         'home':'property','work':'career','finance':'money','child':'children','parenting':'children',
         'career_business':'career','wealth':'money','parents':'family'}

# Distinct, concrete interpretation of the house where each subject’s lord sits.
# The matched row both identifies the subject of the reading and gives its emphasis.
MAP = {
'personality': [
((1,3,5), 'आप अपनी पहल और अपनी सोच से रास्ता निकालना पसंद कर सकते हैं।', 'You may prefer finding your own way through initiative and independent thinking.'),
((2,4,7,11), 'परिवार, करीबी लोग और उनसे मिलने वाला सहयोग आपके फैसलों में बड़ी भूमिका निभा सकते हैं।', 'Family, close relationships and the support you receive from others are important influences on your decisions.'),
((6,8,12), 'मुश्किल परिस्थितियों में आप अपने ढंग से हल खोज सकते हैं, लेकिन हर चिंता अकेले उठाने की जरूरत नहीं है।', 'You may find your own solutions under pressure, but you need not carry every worry alone.'),
((9,10), 'नई समझ और जिम्मेदारी मिलने पर आप अधिक सक्रिय हो सकते हैं।', 'Learning and having responsibilities may bring out your initiative.')],
'mind': [
((1,4,5), 'घर की शांति, अपनी पसंद का समय और रचनात्मक काम मन को स्थिर रखने में मदद कर सकते हैं।', 'A peaceful home, time of your own and creative activities are useful ways to regain a sense of peace.'),
((2,7,11), 'दूसरों के व्यवहार और बातचीत का असर आपके मन पर अधिक पड़ सकता है।', 'Other people’s words and behaviour may weigh especially heavily on your mind.'),
((3,6,10), 'व्यस्त रहने और काम पूरा करने में संतोष मिल सकता है, पर काम से अलग आराम का समय भी जरूरी है।', 'Finishing tasks may give you satisfaction, but time away from work is important too.'),
((8,9,12), 'गहरी सोच, एकांत और अपने अनुभवों को समझने की जरूरत बार-बार महसूस हो सकती है।', 'You may often need solitude and time to make sense of your experiences.')],
'career': [
((1,3,5), 'ऐसा काम जिसमें अपनी पहल, कौशल या नए विचार इस्तेमाल हों, अधिक संतोष दे सकता है।', 'Work that uses your initiative, skills or new ideas offers the most satisfying direction.'),
((2,11), 'आपके काम में लोगों से संबंध बनाना, कमाई बढ़ाना और परिणाम देना विशेष महत्व रख सकते हैं।', 'Building contacts, growing earnings and producing results may be central to your work.'),
((4,7), 'लोगों, ग्राहकों या संसाधनों की जिम्मेदारी संभालने वाला काम आपको अवसर दे सकता है।', 'Work involving responsibility for people, customers or resources are a promising direction.'),
((6,8,12), 'समस्या सुलझाने, जांच-पड़ताल, बदलाव संभालने या पर्दे के पीछे का काम आपके लिए उपयोगी दिशा हो सकता है। काम के रास्ते में बदलाव आएँ तो कौशल को साथ लेकर आगे बढ़ना महत्वपूर्ण है।', 'Problem-solving, investigation, managing change or work behind the scenes are worth considering. If your work changes direction, building skills that carry across jobs could be important.'),
((9,10), 'विशेषज्ञता विकसित करने, निर्णय लेने और बड़ी जिम्मेदारी संभालने वाला काम आपके लिए उपयुक्त हो सकता है।', 'Developing expertise, making decisions and taking greater responsibility are worth considering.')],
'money': [
((1,3,5), 'कमाई बढ़ाने में आपके अपने कौशल और पहल का महत्व रह सकता है।', 'Your own skills and initiative are central to the question of earning more.'),
((2,11), 'कमाई और बचत को साथ बढ़ाने की गुंजाइश दिखाई देती है। नियमित बचत आपकी मेहनत का लाभ टिकाने में मदद कर सकती है।', 'Earning and retaining money are closely linked in this reading. Regular saving may help preserve what your effort brings in.'),
((4,7), 'घर, साझा खर्च और व्यावसायिक संबंध पैसे से जुड़े फैसलों में महत्वपूर्ण हो सकते हैं।', 'Home, shared expenses and business relationships deserve attention in decisions about money.'),
((6,8,12), 'नियमित खर्चों के अलावा अचानक जरूरतें या साझा जिम्मेदारियां बजट को प्रभावित कर सकती हैं।', 'Unexpected expenses or shared responsibilities may affect your budget alongside ordinary costs.'),
((9,10), 'सीखने, अनुभव बढ़ाने और अपने काम में आगे बढ़ने से धन संबंधी अवसर जुड़ सकते हैं।', 'Financial opportunities may be connected to learning, experience and progress in your work.')],
'relationships': [
((1,5,7), 'रिश्ते में व्यक्तिगत पसंद और करीबी जुड़ाव विशेष महत्व रख सकते हैं।', 'Personal choice and a close bond stand out in relationships.'),
((2,4,11), 'रिश्ते पर परिवार, घर की जरूरतों और मित्रों या साझा योजनाओं का असर हो सकता है।', 'Family, the needs of a shared home and social circles or joint plans may influence relationships.'),
((3,9,10), 'साझेदारी में बातचीत, सीखने और जीवन की दिशा पर सहमति खास महत्व रख सकती है।', 'Communication, learning from each other and agreeing on the direction of life deserve particular attention in a partnership.'),
((6,8,12), 'दैनिक जिम्मेदारियां, निजी चिंताएं और अनकही अपेक्षाएं रिश्ते में दूरी बना सकती हैं; खुलकर बात करना महत्वपूर्ण है।', 'Daily responsibilities, private worries and unmet expectations may create distance; honest conversations matter.')],
'family': [
((1,2,4,5), 'अपनों के साथ समय बिताना और घर की जिम्मेदारी संभालना आपके लिए महत्वपूर्ण हो सकता है।', 'Time with family and responsibility for your home are important themes.'),
((3,7,11), 'परिवार में सहयोग लाने के लिए रिश्तेदारों से नियमित संपर्क और स्पष्ट बातचीत महत्वपूर्ण हो सकती है।', 'Keeping in touch with relatives and talking openly may help build family cooperation.'),
((6,8,12), 'परिवार की मुश्किल जरूरतें कभी अतिरिक्त समय या निजी त्याग मांग सकती हैं। अपनी सीमाएं स्पष्ट रखना मददगार होगा।', 'Difficult family needs may sometimes demand extra time or personal sacrifice. Clear boundaries can help.'),
((9,10), 'बड़ों की सीख और काम की जिम्मेदारियां परिवार के फैसलों पर असर डाल सकती हैं।', 'Advice from elders and work responsibilities may shape family decisions.')],
'education': [
((1,3,5), 'अपनी जिज्ञासा और अभ्यास के जरिए सीखना आपके लिए अधिक स्वाभाविक हो सकता है। नए विषय को खुद आजमाने का अवसर उपयोगी होगा।', 'Learning through curiosity and practice may come more naturally to you. Try a new subject hands-on before committing to a long course.'),
((2,4,7,11), 'शांत वातावरण, अच्छे शिक्षक और साथ बैठकर अभ्यास करने से सीखने में मदद मिल सकती है।', 'A calm environment, supportive teachers and learning alongside others may help your studies.'),
((6,8,12), 'किसी मुश्किल विषय को समझने के लिए एक से अधिक कोशिश की जरूरत पड़ सकती है। विषय को छोटे हिस्सों में बांटकर पढ़ना उपयोगी होगा।', 'You may need more than one attempt to understand a difficult subject. Breaking it into smaller parts may help.'),
((9,10), 'गहराई से सीखना और ज्ञान को वास्तविक काम में लगाना आपके लिए संतोषजनक हो सकता है।', 'Studying in depth and using what you learn in practical work may be satisfying.')],
'property': [
((1,2,4,11), 'स्थायी और सुविधाजनक घर बनाने की इच्छा आपके फैसलों में महत्व रख सकती है।', 'Creating a stable, comfortable home may be an important consideration in your decisions.'),
((3,5,9,10), 'काम या सीखने की जरूरत के साथ रहने की व्यवस्था बदलने का विचार आ सकता है।', 'You may consider changing living arrangements as work or learning needs evolve.'),
((6,7,8,12), 'घर के फैसलों में साझा जिम्मेदारियां, रखरखाव और शर्तें विशेष ध्यान मांग सकती हैं।', 'Shared responsibilities, maintenance and agreed terms may deserve extra attention in home-related decisions.')],
'travel': [
((1,3,5,9,12), 'नई जगह, पढ़ाई या नए अनुभवों से आपका जुड़ाव बढ़ सकता है।', 'New places, learning or unfamiliar experiences stand out as interests.'),
((2,4,7,11), 'परिवार, करीबी संबंध या लोगों से मिलने की जरूरत यात्रा की प्रेरणा बन सकती है।', 'Family, close relationships or meeting people may motivate travel.'),
((6,8,10), 'काम या किसी जिम्मेदारी को निभाने के लिए यात्रा करना अधिक महत्वपूर्ण हो सकता है।', 'Travel for work or to meet responsibilities is worth considering.')],
'conflicts': [
((1,3,5,10), 'आप किसी विवाद को पहल करके हल करना पसंद कर सकते हैं। जल्द प्रतिक्रिया देने की बजाय तथ्य जुटाना उपयोगी होगा।', 'You may prefer to take the initiative in disagreements. Gathering facts before reacting can help.'),
((2,4,7,11), 'विवाद में अपने करीबी लोगों और साझा जिम्मेदारियों के कारण निष्पक्ष रहना कठिन लग सकता है।', 'Close connections and shared responsibilities may make it harder to stay impartial in disputes.'),
((6,8,9,12), 'जटिल मतभेदों में धैर्य और सही सलाह लेने की जरूरत पड़ सकती है।', 'Complicated disagreements may require patience and sound advice.')],
'spirituality': [
((1,3,5,9), 'अपने अनुभव और सवालों से विश्वास की समझ बनाना आपको पसंद आ सकता है।', 'You may prefer developing your understanding of faith through personal experience and questions.'),
((2,4,7,11), 'परिवार की परंपराएं और साथ मिलकर किया गया कोई सार्थक काम विश्वास को मजबूत कर सकता है।', 'Family traditions and meaningful activities with others may deepen your sense of purpose.'),
((6,8,10,12), 'सेवा, जिम्मेदारी, आत्मचिंतन और कठिन अनुभवों के जरिए जीवन के अर्थ पर विचार बढ़ सकता है।', 'Service, responsibility, reflection and difficult experiences may encourage you to think about what matters in life.')],
'health': [
((1,2,4,5), 'आराम, खाने-पीने और नियमित दिनचर्या के लिए समय रखना आपके जीवन में उपयोगी विषय हो सकता है।', 'Making time for rest, meals and a steady routine may be a useful theme in your life.'),
((3,6,10,11), 'काम और सक्रियता के साथ आराम का संतुलन बनाए रखना याद रखें।', 'Remember to balance activity and responsibilities with adequate rest.'),
((7,8,9,12), 'बदलते कार्यक्रम और दूसरों की जिम्मेदारियों के बीच अपने आराम का समय सुरक्षित रखना उपयोगी होगा।', 'Protecting time for your own rest amid changing schedules and other people’s needs may help.')],
'children': [
((1,3,5,9), 'बच्चों या युवा लोगों को सीखने, अपनी रुचि खोजने और सवाल पूछने में साथ देना आपके लिए महत्वपूर्ण हो सकता है।', 'Helping children or younger people learn, explore their interests and ask questions may matter to you.'),
((2,4,7,11), 'बच्चों या युवा लोगों के साथ जुड़ाव में परिवार का सहयोग और सुरक्षित माहौल विशेष महत्व रख सकते हैं।', 'Family cooperation and a secure environment may matter especially in your relationships with children or younger people.'),
((6,8,10,12), 'देखभाल या मार्गदर्शन के साथ जिम्मेदारियां बढ़ सकती हैं; समय और सहायता बांटना उपयोगी होगा।', 'Care or mentoring may bring additional responsibilities; sharing time and support can help.')],
}

# Topic-specific expressions of supportive or demanding indicators.
BALANCE = {
'personality': (('आपमें अपने निर्णय पर टिके रहने की क्षमता बन सकती है।','Sticking with your own decisions may become a strength.'),('दूसरों की उम्मीदों और अपनी पसंद में टकराव हो सकता है। फैसला लेने से पहले अपने लिए समय रखें।','Other people’s expectations may conflict with your own preferences. Give yourself time before deciding.')),
'mind': (('मन को संतुलित करने में भरोसेमंद संबंध या दिनचर्या मदद कर सकती है।','Trusted relationships or a steady routine may help you regain your balance.'),('चिंताओं को मन में रखने या किसी बात पर लंबे समय तक सोचने की प्रवृत्ति हो सकती है। भरोसेमंद व्यक्ति से बात करें।','You may keep worries to yourself or dwell on a concern for a long time. Talk to someone you trust.')),
'career': (('अनुभव बढ़ने के साथ अधिक जिम्मेदारी निभाने की क्षमता उभर सकती है।','As you gain experience, you may grow into roles with greater responsibility.'),('काम का दबाव या दिशा बदलने की जरूरत प्रगति को धीमा कर सकती है। एक ही अवसर पर निर्भर रहने के बजाय उपयोगी कौशल बनाते रहें।','Work pressure or changes in direction may slow progress. Keep developing useful skills rather than depending on a single opportunity.')),
'money': (('कमाई के अवसरों को लंबे समय की बचत में बदलना इस विषय की अच्छी संभावना है।','You have room to turn what you earn into lasting savings.'),('कमाई बढ़ने और पैसा हाथ में बचने में फर्क हो सकता है। साझा खर्च और नियमित देनदारियों का हिसाब रखना उपयोगी होगा।','Higher income may not always translate into retained savings. Keeping track of shared expenses and regular commitments may help.')),
'relationships': (('धीरे-धीरे भरोसा और आपसी समझ बनाना संबंध को मजबूत कर सकता है।','Building trust and understanding gradually may strengthen a partnership.'),('जल्दबाजी, अपेक्षाओं में अंतर या जिम्मेदारी का असमान बंटवारा मुश्किल पैदा कर सकता है। साथी की बात सुनना और स्पष्ट समझौते करना उपयोगी होगा।','Haste, different expectations or an uneven division of responsibilities may cause friction. Listen carefully and agree on shared responsibilities.')),
'family': (('परिवार से सहयोग लेकर जिम्मेदारियां संभालने की गुंजाइश है।','Sharing family responsibilities can bring the family closer.'),('हर बात में सहमति जरूरी नहीं होगी; जरूरत से अधिक जिम्मेदारी अकेले न उठाएं।','Agreement may not come easily on every issue; avoid taking on every responsibility alone.')),
'education': (('समझकर सीखने और अनुभव से अपनी योग्यता बढ़ाने की गुंजाइश दिखती है।','You are more likely to learn well through understanding and practical experience.'),('रुकावट या बदलती रुचि से पढ़ाई की गति कम हो सकती है। छोटा लेकिन नियमित अभ्यास मददगार होगा।','Interruptions or changing interests may slow study. Short, regular practice can help.')),
'property': (('स्थिर रहने की व्यवस्था बनाने के प्रयासों को समर्थन मिलता है।','Building a stable home can be a source of satisfaction.'),('रखरखाव, साझा खर्च या बदलती योजनाओं को नजरअंदाज करना मुश्किल बढ़ा सकता है।','Overlooking maintenance, shared costs or changes in plans may create difficulties.')),
'travel': (('नए वातावरण से सीखना और परिचय बढ़ाना उपयोगी हो सकता है।','Learning from new environments and developing contacts may be rewarding.'),('यात्रा में देरी और बदलती जिम्मेदारियों का सामना करने के लिए समय और तैयारी रखें।','Allow time and preparation for delays and changing responsibilities.')),
'conflicts': (('स्पष्ट तैयारी और लगातार प्रयास से मतभेद संभालने की क्षमता उभर सकती है।','Preparation and persistence may help you handle disagreements.'),('विवाद को बढ़ने देने के बजाय समय रहते निष्पक्ष सहायता लेना बेहतर है।','Seeking impartial help early is preferable to allowing a dispute to escalate.')),
'spirituality': (('सीख, चिंतन और अपनी मान्यताओं की समझ को विकसित करने की गुंजाइश है।','Learning and thinking about what you believe can give your life more meaning.'),('कठिन अनुभवों पर अपने विश्वास की कठोर कसौटी न लगाएं; सवाल करना भी स्वाभाविक है।','Avoid making difficult experiences a rigid test of faith; asking questions is natural too.')),
'health': (('नियमित दिनचर्या और आराम को जीवन में जगह देना एक उपयोगी प्राथमिकता है।','Making space for a regular routine and rest is a useful priority.'),('किसी परेशानी को भाग्य का संकेत समझने के बजाय चिकित्सक की सहायता लें; जन्मकुंडली बीमारी की पहचान नहीं कर सकती।','Seek medical attention for symptoms rather than treating them as fate; a birth chart cannot diagnose illness.')),
'children': (('देखभाल में धैर्य और सीखने के अवसर उपलब्ध कराना सकारात्मक दिशा हो सकती है।','Patience and allowing children to learn at their own pace can be strengths in your approach.'),('बच्चों की जरूरतों और अपनी उम्मीदों को अलग रखें; जरूरत पड़ने पर सहायता लेना उपयोगी होगा।','Keep children’s needs separate from your own expectations; ask for support when needed.')),
}
# Detail from chart occupants/aspects, not just the primary lord. The strongest
# topic-relevant influence is selected, so two charts with the same lord house
# need not read identically. Natural tendencies are never categorical traits.
DETAIL = {
'career': {
'Mercury': ('बातचीत, हिसाब, विश्लेषण या डिजिटल कौशल का काम में उपयोग खास तौर पर लाभकारी हो सकता है।','Communication, calculations, analysis or digital skills are worth developing for your work.'),
'Mars': ('तकनीकी काम, जल्दी समस्या सुलझाने या संचालन संभालने में रुचि बन सकती है।','Technical work, quick problem-solving or managing operations stand out as possibilities.'),
'Saturn': ('व्यवस्थित काम, गुणवत्ता और लंबी अवधि की जिम्मेदारी लेना यहां खास महत्व रखता है।','Structured work, quality and long-term responsibility stand out here.'),
'Sun': ('निर्णय लेने, नेतृत्व और अपने काम की जिम्मेदारी लेने पर जोर दिखाई देता है।','Decision-making, leadership and accountability for your work stand out.'),
'Jupiter': ('सिखाने, मार्गदर्शन देने या अनुभव से विशेषज्ञता विकसित करने का काम आकर्षक हो सकता है।','Teaching, advising or developing expertise through experience are worth considering.'),
'Venus': ('रचनात्मक काम, डिजाइन या ग्राहकों की जरूरत समझने वाला काम आकर्षक हो सकता है।','Creative work, design or understanding customer needs are worth considering.'),
'Moon': ('लोगों की जरूरत समझना और बदलती परिस्थितियों के साथ तालमेल बैठाना काम में उपयोगी हो सकता है।','Understanding people and adapting to changing circumstances is worth considering at work.'),
'Rahu': ('नई तकनीक या असामान्य तरह के काम में रुचि हो सकती है, लेकिन तेज बदलाव में सोच-समझकर आगे बढ़ें।','New technology or unconventional work may interest you, but approach rapid changes thoughtfully.'),
'Ketu': ('विशेषज्ञता और गहराई से किसी समस्या को समझने का काम रुचिकर हो सकता है।','Focused specialist work and examining problems in depth are worth considering.'),
},
'mind': {
'Saturn': ('आप अपनी चिंता दूसरों से छिपा सकते हैं; भावनाओं को समय देना जरूरी है।','You may keep concerns to yourself; allow room for your feelings.'),
'Mars': ('किसी परेशानी पर तुरंत प्रतिक्रिया देने का मन हो सकता है। थोड़ी देर रुककर जवाब देना उपयोगी होगा।','You may want to respond to a problem immediately. Pausing before answering may help.'),
'Jupiter': ('समझदारी भरी सलाह या किसी बात का व्यापक अर्थ समझने से मन हल्का हो सकता है।','Good advice or seeing the wider meaning of a situation may ease your mind.'),
'Venus': ('कला, संगीत या सुखद वातावरण से आपको आराम मिल सकता है।','Art, music or pleasant surroundings may help you unwind.'),
'Rahu': ('बहुत सारे विचार या अपेक्षाएं एक साथ होने पर बेचैनी महसूस हो सकती है।','Many simultaneous thoughts or expectations may feel unsettled at times.'),
},
'relationships': {
'Saturn': ('रिश्तों में विश्वसनीयता और जिम्मेदारी आपके लिए आकर्षण से अधिक महत्वपूर्ण हो सकती है।','Reliability and commitment may matter more to you than initial attraction.'),
'Mars': ('मतभेदों में अपनी बात सीधे कहने की प्रवृत्ति हो सकती है। बोलने के साथ सुनना भी जरूरी रहेगा।','You may speak directly in disagreements. Listening will be just as important as speaking.'),
'Moon': ('भावनात्मक समझ और नियमित बातचीत आपके लिए खास जरूरत हो सकती है।','Emotional understanding and regular conversations may be especially important to you.'),
'Rahu': ('रिश्तों में अलग अनुभव या नई उम्मीदें आकर्षित कर सकती हैं। पहले साझा मूल्य समझना बेहतर होगा।','Unfamiliar experiences or new expectations may attract you in relationships. Understand shared values first.'),
'Venus': ('स्नेह जताना और साथ में अच्छा समय बिताना आपके लिए महत्वपूर्ण हो सकता है।','Showing affection and spending enjoyable time together may matter to you.'),
'Jupiter': ('साझा मूल्यों और एक-दूसरे से सीखने पर रिश्ता टिक सकता है।','Shared values and learning from one another may help sustain a relationship.'),
},
'education': {
'Mercury': ('भाषा, गणना, तर्क या जानकारी को व्यवस्थित करके पढ़ना रुचिकर हो सकता है।','Language, calculation, reasoning or organising information may interest you.'),
'Mars': ('उदाहरण, प्रयोग और चीजें बनाकर सीखना अधिक रुचिकर लग सकता है।','Examples, experiments and making things may make learning more engaging.'),
'Jupiter': ('विषय को बड़े संदर्भ में समझना और अच्छे शिक्षक से सीखना खास महत्व रख सकता है।','Understanding the wider context of a subject and learning with a good teacher may matter.'),
'Venus': ('कला, सौंदर्य या दृश्य उदाहरणों से सीखना आपको आकर्षित कर सकता है।','Art, design or visual examples may make learning appealing.'),
'Saturn': ('धीरे लेकिन नियमित अभ्यास से कठिन विषय समझने में मदद मिल सकती है।','Slow, steady practice may help you understand challenging subjects.')
}
}

PLANET_HI={'Sun':'सूर्य','Moon':'चंद्र','Mars':'मंगल','Mercury':'बुध','Jupiter':'गुरु',
           'Venus':'शुक्र','Saturn':'शनि','Rahu':'राहु','Ketu':'केतु'}
EXTRA={}
MAP['mother']=[
((1,2,4,5),'मां या देखभाल करने वाले व्यक्ति से मिलने वाला अपनापन और घर का माहौल आपके लिए महत्वपूर्ण विषय हैं।','Affection from your mother or caregiver and the atmosphere at home are important themes.'),
((3,7,11),'मां या देखभाल करने वाले व्यक्ति से बातचीत और साथ बिताया समय खास महत्व रखता है।','Communication and time spent with your mother or caregiver stand out.'),
((6,8,12),'मां या देखभाल करने वाले व्यक्ति के साथ जिम्मेदारियों के कारण समय कम मिल सकता है।','Responsibilities can leave less time with your mother or caregiver.'),
((9,10),'मां या देखभाल करने वाले व्यक्ति की सलाह और आपकी पढ़ाई या काम की जरूरत साथ जुड़ सकती हैं।','Advice from your mother or caregiver may be closely linked with your learning or work.')
]
MAP['father']=[
((1,2,4,5),'पिता या मार्गदर्शक की सीख अपनी सोच और परिवार की परंपरा में शामिल हो सकती है।','Lessons from your father or a mentor may become part of your own thinking and family traditions.'),
((3,7,11),'पिता या मार्गदर्शक से खुलकर बात करने और अलग राय का सम्मान करने पर जोर है।','Open discussion and respect for different views stand out in the relationship with your father or mentor.'),
((6,8,12),'अलग जिम्मेदारियां पिता या मार्गदर्शक के साथ बातचीत में बाधा बन सकती हैं।','Different responsibilities can get in the way of conversations with your father or mentor.'),
((9,10),'पिता या मार्गदर्शक की सीख का शिक्षा, जिम्मेदारी और जीवन की दिशा से गहरा संबंध दिखता है।','Advice from your father or mentor is closely connected with education, responsibility and life direction in this reading.')
]
MAP['siblings']=[
((1,3,5,9),'भाई-बहन या करीबी साथियों के साथ सीखना, खेलना और अपने विचार साझा करना मुख्य विषय हैं।','Learning, sharing ideas and activities with siblings or close peers are central themes.'),
((2,4,7,11),'भाई-बहन या करीबी साथियों के साथ घर की बातें और आपसी सहयोग महत्वपूर्ण हो सकते हैं।','Home life and cooperation may be important in relationships with siblings or close peers.'),
((6,8,10,12),'अलग दिनचर्या और जिम्मेदारियों के कारण भाई-बहनों से कम मिलना हो सकता है।','Different schedules or responsibilities can reduce time with siblings or close peers.')
]
BALANCE['mother']=(('घर की छोटी-छोटी बातों और भावनाओं को साझा करने से अपनापन बढ़ सकता है।','Sharing ordinary experiences and feelings can nurture closeness.'),('अपनी जरूरतों के बारे में सीधे बताएं; हर बात दूसरे व्यक्ति को खुद समझ आना जरूरी नहीं।','Communicate your needs directly; the other person need not guess every feeling.'))
BALANCE['father']=(('अनुभव से मिलने वाली सीख को अपने फैसलों में इस्तेमाल करना उपयोगी है।','You can benefit from a parent or mentor’s experience while making your own decisions.'),('सलाह और अपने फैसले अलग होने पर सम्मान के साथ बातचीत करना बेहतर है।','If guidance and your own judgement differ, discuss it respectfully.'))
BALANCE['siblings']=(('अपने हिस्से की जिम्मेदारी निभाना और साथ के समय को महत्व देना उपयोगी है।','Doing your share and valuing time together can support this bond.'),('तुलना या गलतफहमी को बढ़ने न दें; अपनी बात साफ कहें।','Avoid allowing comparisons or misunderstandings to grow; say what you mean.'))
MAP['friends']=[
((1,3,5,9),'दोस्ती में साझा रुचियां और सीखने का अवसर महत्वपूर्ण है।','Shared interests and things to learn together are important in friendships.'),
((2,4,7,11),'आपके लिए नियमित साथ और भरोसा दोस्ती की बुनियाद बन सकते हैं।','Regular contact and dependable company are foundations for friendship in this reading.'),
((6,8,10,12),'दोस्ती बनने में समय लग सकता है, खासकर जब दूसरे कामों की जिम्मेदारी ज्यादा हो।','Friendships can take time to develop, especially when other responsibilities compete for attention.'),
]
BALANCE['friends']=(('दोस्तों के साथ सहयोग करना और उनकी बात समझना अच्छी दिशा है।','You can build strong friendships by working together and listening to each other.'),
('दोस्ती में हर बात पर सहमत होना जरूरी नहीं; जरूरत पड़े तो भरोसेमंद व्यक्ति से बात करें।','Friends do not need to agree about everything. If necessary, talk things through with someone you trust.'))
# These are separate questions, not predictions about the personalities of
# people whose own birth details are unavailable.
SPEC.update({
    'family_culture':(2,(2,4,9,11),('Moon','Jupiter'),None),
    'spouse':(7,(2,7,11),('Venus',),9),
    'marriage':(7,(2,7,11),('Venus',),9),
    'child_nature':(5,(1,4,5,9),('Jupiter','Mercury'),7),
    'child_self':(1,(1,4,5),('Moon','Mercury'),None),
})
MAP['family_culture']=[
((1,2,4,5),'परिवार में अपनापन, निजी फैसलों और घर की परंपराओं का मेल आपके लिए खास मायने रखता है। परिवार से जुड़ाव और अपनी स्वतंत्रता, दोनों की जरूरत को समझना जरूरी है।','Belonging, personal choices and the traditions of home have particular importance in your experience of family. Your need to belong and your need for independence both deserve room.'),
((3,7,11),'परिवार का अनुभव केवल साथ रहने से नहीं, बातचीत और आपसी सहयोग से भी बनता है। रिश्तेदारों या करीबी साथियों के साथ मिलकर फैसले लेने की जरूरत रह सकती है।','Your experience of family is shaped not only by living together but by communication and mutual support. Decisions involving relatives or close companions may require cooperation.'),
((6,8,12),'परिवार में किसी समस्या या कठिन जरूरत को संभालना आपके अनुभव का महत्वपूर्ण विषय हो सकता है। कभी-कभी व्यावहारिक जिम्मेदारी भावनात्मक जुड़ाव से अधिक समय ले सकती है।','Managing difficult family needs may be a significant theme in your experience. Practical responsibilities can sometimes occupy more time than emotional connection.'),
((9,10),'परिवार के मूल्यों, बड़ों की सीख और आपकी अपनी जिम्मेदारियों में गहरा संबंध दिखता है। आपके लिए परिवार की प्रतिष्ठा या परंपरा का प्रश्न अपने लक्ष्य चुनने से जुड़ सकता है।','Family values, guidance from elders and your responsibilities are closely connected in this interpretation. Respect for family traditions may influence how you choose your own goals.')
]
MAP['spouse']=[
((1,5,7),'आप उस साथी के साथ सहज महसूस कर सकते हैं जो आपके निजी फैसलों का सम्मान करे, अपनी बात स्पष्ट कहे और साथ में समय बिताना पसंद करे। रिश्ते में समानता आपके लिए महत्वपूर्ण है।','You are likely to value a partner who respects your choices, speaks openly and enjoys spending time together. Equality within the partnership is an important theme.'),
((2,4,11),'आपको ऐसा साथी पसंद आ सकता है जिसके साथ घर, बचत, परिवार और साझा योजनाओं पर व्यावहारिक सहमति बन सके। केवल भावनात्मक आकर्षण लंबे समय की जरूरतें पूरी नहीं करता।','You may value a partner with whom you can agree practically on home life, savings, family and shared plans. Emotional attraction alone does not meet long-term needs.'),
((3,9,10),'आपके लिए ऐसा साथी अच्छा लग सकता है जो बातचीत कर सके, सीखने में रुचि रखे और जीवन की अपनी दिशा भी बना रहा हो। एक-दूसरे के काम और विचार का सम्मान महत्वपूर्ण रहेगा।','You may appreciate a partner who communicates, enjoys learning and is developing an independent direction in life. Respect for each other’s work and views is important.'),
((6,8,12),'आपको ऐसे संबंध की जरूरत महसूस हो सकती है जिसमें मुश्किल बातों पर भी भरोसे से चर्चा हो सके। मुश्किल जिम्मेदारियों को संभालते समय साथी से अपेक्षा स्पष्ट रखना उपयोगी है।','You may need a relationship where even difficult matters can be discussed with trust. When responsibilities become complicated, clarity about what you expect from a partner helps.')
]
MAP['marriage']=[
((1,5,7),'विवाह में निजी पसंद और आपसी जुड़ाव का महत्व है। साथ रहने के बाद भी अपने फैसलों और साझा जिम्मेदारियों के बीच संतुलन बनाना मुख्य विषय है।','Personal choice and a sense of connection are central to marriage in this reading. Maintaining a balance between individual decisions and shared duties is an important theme.'),
((2,4,11),'विवाह के बाद घर, परिवार और साझा खर्च की व्यवस्था महत्वपूर्ण विषय बन सकते हैं। जीवनसाथी से उम्मीदें स्पष्ट होने पर रोजमर्रा की जिम्मेदारी संभालना आसान हो सकता है।','Marriage brings home arrangements, family relationships and shared expenses into focus in this reading. Clear mutual expectations can make everyday responsibilities easier to manage.'),
((3,9,10),'विवाह और जीवन की दिशा साथ-साथ चलने वाले विषय दिखते हैं। पढ़ाई, काम, रहने की जगह और जीवन के लक्ष्यों पर सहमति बनाना महत्वपूर्ण है।','Marriage and the direction of life are closely connected here. Agreement about studies, work, where to live and long-term goals deserves particular attention.'),
((6,8,12),'विवाह की व्यावहारिक जिम्मेदारी इस कुंडली का सावधानी वाला विषय है। मतभेद होने पर उन्हें टालने के बजाय समय लेकर स्पष्ट बात करना बेहतर होगा।','The practical responsibilities of marriage are an area for particular care in this reading. When disagreements arise, it is better to take time for an honest discussion than to avoid them.')
]
MAP['child_nature']=[
((1,3,5,9),'बच्चों या युवा लोगों के साथ आपका रिश्ता सवाल पूछने, सीखने और अपनी रुचि विकसित करने पर अधिक केंद्रित हो सकता है। अपनी पसंद थोपने के बजाय खोजने का अवसर देना उपयोगी है।','Your relationship with children or younger people may focus on curiosity, learning and discovering their interests. Give them opportunities to explore rather than imposing your own preferred path.'),
((2,4,7,11),'बच्चों या युवा लोगों के साथ आपका जुड़ाव सुरक्षित माहौल, अपनापन और नियमित साथ से विकसित हो सकता है। घर में उनकी बात सुनने का समय रखना विशेष रूप से उपयोगी है।','Your connection with children or younger people may develop through a secure environment, affection and dependable company. Make space for listening to them at home.'),
((6,8,10,12),'बच्चों या युवा लोगों के साथ आपका संबंध देखभाल और उनके सामने आने वाली कठिनाइयों को समझने से जुड़ सकता है। हर समस्या का हल खुद देने की बजाय उम्र के अनुसार मदद करना उपयोगी है।','Your relationship with children or younger people may be shaped by care and understanding their difficulties. Offer age-appropriate help instead of trying to solve every problem for them.')
]
MAP['child_self']=[
((1,3,5),'बच्चे के लिए खुद कुछ आजमाने, सवाल पूछने और खेल के जरिए नई बातें सीखने की रुचि महत्वपूर्ण हो सकती है। उसे छोटे चुनाव करने दें और उसके वास्तविक अनुभवों को ध्यान से देखें।','Trying things, asking questions and discovering new ideas through play may be important for this child. Offer small choices and observe what the child actually enjoys.'),
((2,4,7,11),'परिवार और करीबी साथियों के बीच अपनापन तथा नियमित दिनचर्या बच्चे को सहज महसूस करा सकती है। नए माहौल में जाने के लिए उसे समय देना उपयोगी होगा।','A sense of belonging with family and close companions and a steady routine may help the child feel comfortable. Give the child time to adjust to unfamiliar surroundings.'),
((6,8,12),'नए अनुभवों को समझने में बच्चे को अपना समय और भरोसेमंद सहारा चाहिए हो सकता है। मुश्किल होने पर तुरंत निष्कर्ष निकालने के बजाय उसकी बात या व्यवहार ध्यान से समझें।','The child may benefit from time and trusted support when trying to understand new experiences. If something is difficult, pay attention to what the child says or does rather than labelling their behaviour.'),
((9,10),'नए अनुभव, कहानी और छोटे काम की जिम्मेदारी से बच्चे की जिज्ञासा को सहायता मिल सकती है। उसकी अपनी गति और रुचि का आदर करें।','New experiences, stories and age-appropriate responsibilities may help encourage curiosity. Respect the child’s own pace and interests.')
]
BALANCE['child_self']=(('प्रयास की सराहना और सुरक्षित माहौल में अभ्यास बच्चे को अपना विश्वास बढ़ाने में मदद दे सकते हैं।','Recognising effort and allowing practice in a safe setting can support the child’s confidence.'),('बच्चे के स्वभाव को स्थायी नाम न दें। जब उसे चिंता या निराशा हो तो धैर्य से सुनें और उम्र के अनुसार सहायता दें।','Avoid permanent labels about the child’s personality. Listen patiently when the child is worried or frustrated and offer age-appropriate support.'))
BALANCE.update({
'family_culture':(('परिवार के अनुभवों से मिली सीख को आगे ले जाने की गुंजाइश है; अपनी जरूरतों के लिए भी जगह बनाएं।','Experiences and lessons from family can be carried forward constructively; leave room for your own needs as well.'),('परंपरा निभाने और अपनी सीमाएं तय करने में फर्क रखें। किसी बात पर असहमति का मतलब परिवार से दूरी बनाना जरूरी नहीं है।','Distinguish respecting tradition from giving up personal boundaries. A difference of views does not have to mean family estrangement.')),
'spouse':(('साथी का वास्तविक व्यवहार और जिम्मेदारी निभाने का तरीका समझना रिश्ते की अच्छी बुनियाद बनेगा।','Getting to know a partner’s actual behaviour and how they handle responsibilities is a constructive basis for a relationship.'),('साथी के बारे में अपने मन में बनी छवि और उनके वास्तविक व्यवहार में अंतर हो सकता है। अनुमान लगाने के बजाय उनकी बात सुनें।','Your image of a partner and their actual behaviour can differ. Listen rather than making assumptions.')),
'marriage':(('साझेदारी में भरोसा और जिम्मेदारी समय के साथ मजबूत किए जा सकते हैं। घर और पैसे की योजना अलग-अलग सोचने के बजाय साथ तय करें।','Trust and commitment can be strengthened over time. Make plans for home and money together rather than assuming agreement.'),('रोजमर्रा की जिम्मेदारियों का बोझ एक व्यक्ति पर ज्यादा पड़ने से नाराजगी हो सकती है। काम बांटने और मतभेद सुनने की आदत उपयोगी है।','Resentment can build when one person carries too many everyday obligations. Discuss how responsibilities are shared and listen during disagreements.')),
'child_nature':(('अपने अनुभव से बच्चों या युवाओं को आगे बढ़ने का विश्वास देना उपयोगी है, लेकिन उनकी वास्तविक रुचि सुनना भी उतना जरूरी है।','Your experience can help children or young people build confidence, provided you also listen to their actual interests.'),('कठिनाई आने पर उनकी तुलना किसी और से न करें। उम्र के अनुसार समय, मदद और सरल अपेक्षाएं रखें।','Avoid comparing them with others when they struggle. Offer time, support and age-appropriate expectations.'))
})
DETAIL['spouse']={
 'Saturn':('बातों से अधिक नियमित व्यवहार और जिम्मेदारी निभाने वाला साथी आपके लिए भरोसेमंद लग सकता है।','A partner who follows through on commitments and handles ordinary responsibilities may earn your trust more than someone who makes impressive promises.'),
 'Moon':('आपके लिए ऐसा साथी महत्वपूर्ण हो सकता है जो आपकी भावनाओं की बात सुने और अपनी भावनाएं भी साफ बताए।','You may value a partner who listens to your feelings and communicates their own clearly.'),
 'Mars':('आप स्पष्ट और पहल करने वाले साथी की ओर आकर्षित हो सकते हैं, लेकिन दोनों का एक-दूसरे को सुनना जरूरी है।','Directness and initiative may appeal to you in a partner, but mutual listening matters.'),
 'Venus':('प्यार जताने, साथ में रुचियां बांटने और एक-दूसरे को सम्मान देने की जरूरत महत्वपूर्ण है।','Affection, shared enjoyment and mutual respect may be important qualities to you.'),
 'Jupiter':('साझा मूल्य, सीखने की इच्छा और समझदारी से मुश्किल फैसले लेने का तरीका आपके लिए महत्व रख सकता है।','You may value shared principles, willingness to learn and good judgement in difficult choices.'),
 'Rahu':('नए या अलग अनुभव वाला साथी दिलचस्प लग सकता है। आकर्षण के साथ वास्तविक मेल-जोल भी समझें।','A partner with different experiences may interest you. Alongside attraction, consider actual compatibility.'),
}
DETAIL['marriage']={
 'Saturn':('विवाह का टिकाऊ हिस्सा रोज की जिम्मेदारी है। यदि दोनों व्यस्त रहें तो साझा समय और काम के बंटवारे को तय करना अहम होगा।','A lasting partnership depends on everyday commitment. If both people are busy, deliberately agree on shared time and division of work.'),
 'Moon':('विवाह में केवल फैसले ही नहीं, उन फैसलों से जुड़ी भावनाएं समझना भी महत्वपूर्ण रहेगा।','In marriage, understanding the feelings behind a decision matters as much as the decision itself.'),
 'Mars':('मतभेद में जल्दी प्रतिक्रिया देने से बातचीत बिगड़ सकती है। जब दोनों शांत हों तभी मुश्किल विषय उठाएं।','A quick reaction during an argument may make discussion harder. Raise difficult issues when both people are calm.'),
 'Venus':('रोज के काम के बीच अपनापन जताना और साथ में अच्छा समय बिताना रिश्ते की देखभाल का हिस्सा है।','Showing affection and making time for enjoyable activities amid daily duties is part of nurturing a partnership.'),
 'Jupiter':('जीवन के लंबे लक्ष्यों पर बातचीत और एक-दूसरे से सीखते रहना विवाह में महत्वपूर्ण विषय हैं।','Discussing long-term goals and continuing to learn from each other are central themes in marriage.'),
 'Rahu':('बदलती उम्मीदों के बारे में समय पर बात करना जरूरी है; अनुमान लगाने से गलतफहमी हो सकती है।','Discuss changing expectations early; assumptions may lead to misunderstandings.'),
}
# Status is only user-provided context, never inferred from chart.
STATUS_TEXT={
 'unmarried':('यदि विवाह करने का विचार है तो साथी चुनते समय व्यवहार, साझा मूल्य और जीवन की जरूरतों पर स्पष्ट बात करें। कुंडली विवाह की तारीख या साथी की पहचान तय नहीं करती।','If you are considering marriage, discuss behaviour, shared values and practical needs before making a choice. This reading does not determine a wedding date or identify a partner.'),
 'married':('वर्तमान विवाह में इन बातों को आपसी समझ बढ़ाने के लिए इस्तेमाल करें। यह किसी नए विवाह या संबंध टूटने की भविष्यवाणी नहीं है।','Use these themes to understand your existing marriage more clearly. They do not predict a new marriage or the end of your present relationship.'),
 'separated':('अलग रहने की स्थिति में इन विषयों को अपनी जरूरत और सीमाएं समझने के लिए पढ़ें। यह समझौते या दोबारा साथ आने का दावा नहीं है।','If separated, read these themes as a way to understand your needs and boundaries. They do not say that reconciliation will occur.'),
 'divorced':('पिछले संबंध से मिली सीख और भविष्य की अपनी पसंद पर विचार किया जा सकता है। यह दोबारा विवाह होने की भविष्यवाणी नहीं है।','Reflect on lessons from past relationships and on future choices if relevant. This does not predict remarriage.'),
 'widowed':('इस समय आपके लिए जो संबंध और सहारा महत्वपूर्ण हैं, उनका सम्मान करें। यह किसी तरह की हानि या नए विवाह की भविष्यवाणी नहीं है।','Respect the relationships and sources of support that matter to you now. This is not a prediction of loss or remarriage.'),
 'unspecified':('यह विवाहित या अविवाहित होने का अनुमान नहीं है। इसे अपनी वर्तमान स्थिति के अनुसार पढ़ें।','This does not assume whether you are married. Read it in the context of your present circumstances.')
}
CHILD_MAP={'spouse':'friends','marriage':'friends','child_nature':'child_self','career':'education','money':'education','relationships':'friends','children':'education','property':'family','conflicts':'family'}

def _actual_key(F,key):
    key=ALIASES.get(key,key)
    if key not in SPEC: raise KeyError(key)
    if F.child: key=CHILD_MAP.get(key,key)
    return key

# Secondary connections add a second concrete dimension to each answer.
# Read the exact relationship between two areas, not a numerical score.
# Tuple: secondary house, connected houses, connected reading, otherwise omitted.
SECONDARY={
 'personality':(3,(1,3,5,10),('अपनी बात कहने और पहल लेने की आदत आपके फैसलों का महत्वपूर्ण हिस्सा बन सकती है। किसी नए काम में पहले खुद छोटा प्रयास करके देखना अच्छा रहेगा; केवल दूसरों की राय से अपनी योग्यता तय न करें।','Speaking up and taking initiative may be an important part of how you make decisions. Try a small step yourself when approaching something unfamiliar rather than measuring your ability entirely by other people’s opinions.')),
 'mind':(5,(1,3,5,9),('जब मन किसी बात में उलझा हो तो उसे लिखना, समझना या रचनात्मक काम में लगाना आपको दिशा दे सकता है। मन की शांति को केवल समस्या हल हो जाने पर निर्भर न रखें।','When something occupies your mind, writing it down, examining it or doing creative work can give you direction. Try not to make peace of mind contingent on solving every problem.')),
 'career':(6,(2,6,10,11),('रोज के काम और आय में संबंध महत्वपूर्ण है। ऐसे काम में अवसर पहचानें जिसमें आपकी मेहनत दिखाई दे और भूमिका की अपेक्षाएं साफ हों; इससे जिम्मेदारियां बढ़ने पर अपनी प्रगति समझ सकेंगे।','The link between day-to-day service and earning stands out. Look for a role where your contribution is visible and expectations are clear; this helps you assess progress when responsibilities grow.')),
 'money':(12,(2,4,7,11,12),('घर, साझा योजनाओं या अपनी सुविधाओं पर खर्च कमाई के साथ बढ़ सकता है। किसी बड़े खर्च से पहले यह अलग करें कि कौन सा खर्च एक बार का है और कौन सा हर महीने दोहराएगा।','Expenses for home, joint plans or personal comfort may grow alongside earnings. Before a major expense, distinguish a one-time cost from a continuing monthly commitment.')),
 'education':(9,(1,5,9,10),('शिक्षा का लाभ तब अधिक समझ आएगा जब उसे केवल परीक्षा के अंक तक सीमित न रखें। किसी विषय पर खुद सवाल बनाकर उसका उत्तर ढूंढना या किसी दूसरे को समझाना सीखने का अच्छा तरीका हो सकता है।','Learning is more meaningful when it is not restricted to exam marks. Forming your own questions, finding answers or explaining a subject to someone else can be a constructive way to learn.')),
 'relationships':(2,(2,4,7,11),('परिवार की अपेक्षा और निजी संबंध के फैसले एक-दूसरे को प्रभावित कर सकते हैं। किसी महत्वपूर्ण फैसले से पहले अपनी जरूरत और घर की जरूरत अलग-अलग पहचानना अच्छा रहेगा।','Family expectations and private relationship decisions may influence one another. Before an important choice, distinguish your own needs from those of the household.')),
 'family':(4,(1,2,4,7,9),('परिवार के लिए साथ का अर्थ केवल बड़े अवसरों पर मिलना नहीं है। रोजमर्रा की छोटी जिम्मेदारियां, घर का माहौल और एक-दूसरे का हाल जानना भी खास महत्व रख सकते हैं।','For you family togetherness may mean more than meeting on special occasions. Small daily responsibilities, the home environment and checking in with each other can matter greatly.')),
 'family_culture':(9,(1,2,4,9,10),('बड़ों की सीख आपके लिए उपयोगी सहारा बन सकती है, लेकिन हर सलाह को अपनी आज की परिस्थिति में समझना जरूरी है। कुछ परंपराएं निभाना और कुछ फैसले अपने तौर पर करना एक साथ संभव है।','Advice from elders may be a useful source of support, but consider each piece of advice in your circumstances today. It is possible to honour some traditions and make other choices for yourself.')),
 'mother':(2,(2,4,9,11),('घर की जिम्मेदारियों में सहयोग और भावनात्मक बातों के लिए अलग समय रखना उपयोगी है। सिर्फ काम के बारे में बात करने से अपनापन अपने आप नहीं बढ़ता।','Sharing home responsibilities and separately making time for emotional conversations can help. Talking only about tasks does not automatically create closeness.')),
 'father':(10,(2,4,9,10,11),('काम या जीवन की भूमिका के बारे में बड़ों की उम्मीद का असर रह सकता है। उनकी सलाह को अवसर और अनुभव की तरह लें, लेकिन अपनी क्षमता और वास्तविक परिस्थिति के आधार पर फैसला करें।','An elder’s expectations about work or your place in life may influence you. Treat their advice as a source of experience while making choices according to your own abilities and circumstances.')),
 'siblings':(11,(1,2,3,7,11),('साथ मिलकर काम करने और जरूरत के समय एक-दूसरे की मदद करने का विषय महत्वपूर्ण है। सहयोग को तुलना या बराबर परिणाम की उम्मीद से अलग रखना अच्छा होगा।','Working together and helping one another in times of need are important themes. Keep cooperation separate from comparisons or expecting identical outcomes.')),
 'friends':(3,(1,3,5,7,11),('दोस्ती बनाए रखने में आपकी अपनी पहल और बातचीत का महत्व रह सकता है। जिनके साथ साझा रुचि हो उनके साथ नियमित संपर्क रखना उपयोगी होगा।','Your initiative and communication may matter in maintaining friendships. Regular contact with people who share an interest can help.')),
 'spouse':(4,(2,4,7,11),('साथ रहने की व्यवस्था, निजी समय और परिवार से जुड़े फैसले आपके लिए महत्वपूर्ण हो सकते हैं। साथी के वास्तविक व्यवहार में देखें कि वह आपकी बात सुनता है और समझौता करने के लिए तैयार है या नहीं।','Living arrangements, personal time and family decisions may matter to you. Look at a partner’s actual behaviour to understand whether they listen to you and are willing to compromise.')),
 'marriage':(2,(2,4,7,11),('पैसे और घर के फैसले विवाह के रोजमर्रा के अनुभव पर असर डाल सकते हैं। बचत, काम का बंटवारा और परिवार की जरूरतों के बारे में एक ही बात समझ लेना जरूरी है; चुप्पी को सहमति न मानें।','Money and home decisions can shape everyday marriage. Discuss savings, division of work and family needs so both people understand the arrangement; silence should not be treated as agreement.')),
 'children':(4,(2,4,5,9),('देखभाल का मतलब केवल पढ़ाई या सफलता पर जोर देना नहीं है। बच्चे या युवा व्यक्ति की पसंद, खेल, आराम और अपनी बात कहने की गुंजाइश भी महत्वपूर्ण है।','Caregiving means more than focusing on studies or achievement. A child or young person’s own preferences, play, rest and opportunity to speak also matter.')),
 'child_nature':(9,(1,4,5,9),('मार्गदर्शन में अपनी सीख और मूल्य साझा करना सहज लग सकता है। लेकिन नई पीढ़ी अपनी रुचि और प्रश्न खुद बनाएगी; उसकी वास्तविक प्रतिभा को देखकर सहयोग की दिशा चुनें।','Sharing what you have learnt and what you value may come naturally in your role as a guide. Younger people will develop their own interests and questions; choose support based on their actual abilities.')),
 'child_self':(5,(1,3,4,5,9),('बच्चे की सीखने की रुचि को कहानी, खेल और छोटे प्रयोगों के जरिए देखें। कौन सा काम उसे खुशी देता है और वह किस तरह मदद मांगता है, ये उसके वास्तविक स्वभाव के बेहतर संकेत हैं।','Observe the child’s learning interests through stories, games and small experiments. What brings the child joy and how they ask for help are better clues to their actual personality.')),
 'property':(2,(2,4,7,11),('रहने की व्यवस्था और परिवार के पैसे की जरूरत को अलग नहीं देखा जा सकता। किसी बदलाव से पहले घर में रहने वाले लोगों की रोज की जरूरत, रखरखाव और खर्च एक साथ समझें।','Living arrangements and family resources cannot be considered in isolation. Before a change, review household members’ everyday needs, maintenance and expenses together.')),
 'travel':(12,(1,3,9,10,12),('दूर रहकर कुछ सीखना या नई परिस्थिति समझना आकर्षक हो सकता है। यात्रा या स्थान बदलने की योजना में आराम, संपर्क और अपनी जिम्मेदारी के लिए व्यवस्था बनाएं।','Learning away from familiar surroundings or adapting to a new setting may be appealing. Plan for rest, communication and your existing responsibilities when travelling or relocating.')),
 'conflicts':(3,(1,3,6,10),('अपनी बात रखना और समस्या का लिखित या स्पष्ट विवरण देना मतभेद सुलझाने में उपयोगी हो सकता है। प्रतिक्रिया देने से पहले यह पूछें कि क्या तथ्य स्पष्ट हैं या आप किसी अनुमान पर आगे बढ़ रहे हैं।','Expressing your view and giving a clear account of the issue may help resolve disputes. Before responding, ask whether the facts are clear or you are proceeding on an assumption.')),
 'spirituality':(5,(1,5,9,12),('विश्वास की समझ केवल परंपरा निभाने तक सीमित नहीं हो सकती। पढ़ना, प्रश्न करना और रोज के व्यवहार में अपने मूल्यों को निभाना भी आपके लिए महत्वपूर्ण हो सकता है।','Your understanding of faith may extend beyond observing traditions. Reading, asking questions and living by your values in everyday behaviour may also matter.')),
 'health':(6,(1,3,6,10,12),('व्यस्त दिनों में अपनी दिनचर्या को पूरी तरह बदल देने के बजाय सोने, नियमित भोजन और आराम का समय तय रखना उपयोगी है। किसी बीमारी के बारे में इस व्याख्या से निष्कर्ष न निकालें।','On busy days, setting aside time for sleep, regular meals and rest may be more useful than abandoning your routine altogether. Do not draw conclusions about illness from this interpretation.')),
}

# Independent corroboration for family and education/wealth readings.
# Each row interprets an actual natural significator’s location in a concrete
# area, with language specific to the question. It describes the native’s
# experience, never another person’s hidden character or prognosis.
DEEP_SIGNIFICATOR={
 'mother':('Moon',[
 ((1,4,5),'मां के साथ संबंध में भावनात्मक सुरक्षा और अपनापन प्रमुख विषय हैं। बचपन का माहौल और जरूरत पड़ने पर मिले सहारे की याद आपके लिए लंबे समय तक मायने रख सकती है। घर की शांति या तनाव को आप निजी तौर पर ज्यादा महसूस कर सकते हैं।','The connection with your mother or caregiver is read chiefly through emotional security and closeness. Memories of how support was provided in childhood can remain significant to you. You may experience peace or tension within the household quite personally, rather than seeing it as something separate from your own life.'),
 ((2,7,11),'आपके लिए मां से जुड़ाव का अनुभव बातचीत, साझा परिवार और दूसरे करीबी लोगों के बीच बनता है। साथी या परिवार की अलग जरूरत होने पर मां से संबंध में भी संतुलन का सवाल उठ सकता है। इसका अर्थ मां के स्वभाव या व्यवहार का निश्चित दावा नहीं है।','Your bond with your mother or caregiver is intertwined with communication and responsibilities at home. When a partner or another relative has different needs, you may need to make time for your mother amid those demands. Closeness and competing family obligations can coexist.'),
 ((3,9,10),'आप मां या देखभाल करने वाले व्यक्ति की सीख को अपने फैसलों और काम के अनुभव से जोड़कर देख सकते हैं। रोज साथ रहने से अधिक किसी बात या सलाह का आपके भविष्य की दिशा पर असर रह सकता है।','You may connect a caregiver’s influence with decisions, learning and the responsibilities you take on. A particular lesson or conversation can remain important even when day-to-day contact is limited. The importance of that guidance is separate from whether your paths and priorities always agree.'),
 ((6,8,12),'मां से संबंध में कभी सहायता देना या लेना आसान नहीं लग सकता, खासकर जब अलग जिम्मेदारियां हों। इस कुंडली में देखभाल का अनुभव केवल सुख देने वाला नहीं बल्कि निजी चिंता या समय की मांग से भी जुड़ सकता है।','Care can have a more complicated place in this maternal relationship. Giving or receiving help may involve effort when circumstances or responsibilities differ. The interpretation concerns the way you look after children and private concern, not illness or misfortune in your mother’s life.')
 ]),
 'father':('Sun',[
 ((1,5,9),'पिता या मार्गदर्शक से मिली मान्यता और सीख आपकी अपनी पहचान बनाने में अहम हो सकती है। उनके विचार स्वीकार करना और अपनी समझ से फैसला करना दो अलग जरूरतें हैं। अपने लक्ष्य उनके लक्ष्य जैसे हों यह जरूरी नहीं है।','Recognition and guidance from a father or mentor can have a lasting place in the way you form your own identity. The need for their approval and the need to make independent decisions may not always coincide. Their ambitions need not be identical to your own.'),
 ((2,4,7,11),'पिता से संबंध में परिवार की प्रतिष्ठा, साझा जिम्मेदारियां और जीवन में आगे बढ़ने की अपेक्षा महत्वपूर्ण विषय हो सकते हैं। आपके लिए उपलब्धि केवल निजी संतोष की बात नहीं, परिवार और करीबी लोगों के साथ बांटी जाने वाली बात भी हो सकती है।','Your relationship with your father or mentor may be closely tied to family responsibilities and expectations of progress. Achievement may feel like more than a private satisfaction; it can also be something you want to share with, or be recognised for by, your family. Expectations may be supportive but can also feel demanding.'),
 ((3,6,10),'लक्ष्य, मेहनत और जिम्मेदारी पिता या किसी मार्गदर्शक से जुड़ी आपकी समझ पर असर डाल सकते हैं। उनकी सलाह को काम में उपयोग करने की इच्छा और अपना रास्ता बनाने की जरूरत दोनों रह सकती हैं।','Work, initiative and accountability are prominent in your experience of paternal guidance. You may want to put an elder’s lessons into practice while also wanting a chance to build something through your own efforts. The two motives can encourage progress or create pressure to prove yourself.'),
 ((8,12),'पिता से मिली सीख या अपेक्षा को समझने के लिए समय और निजी विचार की जरूरत हो सकती है। संबंध का महत्व कितनी बार साथ मिलते हैं इससे अकेले तय नहीं होता।','The significance of paternal guidance may be something you understand gradually and privately. The relationship’s importance need not correspond to how often you meet or how much is openly expressed. This does not establish the father’s circumstances or character.')
 ]),
 'siblings':('Mars',[
 ((1,3,5,10),'भाई-बहनों या साथियों से संबंध में पहल, प्रतियोगिता और अपनी जगह बनाने का विषय दिखता है। साथ मिलकर किसी काम में भाग लेना उपयोगी अनुभव हो सकता है, लेकिन अपनी उपलब्धि की तुलना दूसरे की उपलब्धि से करना तनाव भी पैदा कर सकता है।','Initiative, friendly competition and finding an independent place are important themes in sibling relationships. Working toward a common goal can provide a satisfying sense of teamwork, but competition can become uncomfortable if each person’s progress is measured against the other’s.'),
 ((2,4,7,11),'भाई-बहनों के साथ व्यवहार में परिवार या साझा साधनों की जरूरत और एक-दूसरे से अपेक्षा का संबंध दिखता है। अपने हिस्से की जिम्मेदारी और दूसरे के हिस्से में फर्क समझना खास महत्व रख सकता है।','Sibling relationships are read in connection with shared household needs, resources and expectations. There can be considerable energy for helping one another, yet disagreements over who is responsible for something or how decisions are made may become more significant than the matter itself.'),
 ((6,8,12),'भाई-बहनों के संबंध में जिम्मेदारी या अलग प्राथमिकताओं के कारण कभी दूरी महसूस हो सकती है। किसी मुश्किल काम में सहयोग और अपने निजी निर्णय की स्वतंत्रता दोनों की जरूरत रह सकती है। यह उनके स्वभाव, स्वास्थ्य या जीवन की निश्चित जानकारी नहीं है।','Separate responsibilities and private priorities may complicate contact with siblings. One person may be looking for cooperation when the other needs room to deal with a matter independently. The difficulty is more likely to be finding common ground than a lack of affection.'),
 ((9,),'अलग विचारों और सीखने के अनुभवों से भाई-बहनों के बीच संबंध की दिशा बदल सकती है। अपनी पसंद और परंपरा पर बातचीत का अनुभव भी रिश्ते का हिस्सा हो सकता है।','Differences of opinion, outlook and learning experiences may have a bearing on sibling relationships. Discussions about traditions or personal choices can reveal different approaches to life without necessarily weakening the underlying bond.')
 ]),
 'family':('Moon',[
 ((1,4,5),'घर का माहौल और परिवार की भावनात्मक प्रतिक्रिया आपके लिए विशेष रूप से मायने रख सकती है। निजी फैसले लेते समय केवल सुविधा नहीं, परिवार में अपनापन महसूस होना भी आपके अनुभव को आकार दे सकता है।','The emotional atmosphere at home may matter to you as much as its practical arrangements. Personal decisions can be affected by whether you feel understood and included, not simply by whether they are convenient. Family support can therefore be important to how at ease you feel in other areas of life.'),
 ((2,7,11),'रिश्तेदारों और करीबी लोगों से आपका भावनात्मक जुड़ाव साझा योजनाओं और जवाबदेही से जुड़ा है। दूसरे व्यक्ति की जरूरत और अपनी जरूरत अलग होने पर परिवार की बात मन पर अधिक असर डाल सकती है।','Your emotional connection with family is closely linked to shared plans and expectations among close people. When another person’s needs differ from your own, the resulting conversation may carry more emotional weight than an ordinary practical disagreement. Familiar relationships can provide support while also exposing sensitive priorities.'),
 ((3,6,10),'काम की जिम्मेदारियां और संपर्क की व्यस्तता पारिवारिक अनुभव को आकार दे सकती हैं। समय और ध्यान बांटने की जरूरत रहे तो परिवार से प्रेम होना और हमेशा उपलब्ध रहना अलग बातें हैं।','Daily work, communication and obligations can shape your experience of family life. Having affection for family members and being available to them at every moment are different things. This chart reading makes the balance between time, attention and practical duties an important issue.'),
 ((8,9,12),'परिवार के कुछ अनुभव आपके लिए अंदरूनी विचार, विश्वास या निजी समझ से जुड़े रह सकते हैं। हमेशा खुलकर बात न कर पाने से किसी विषय पर अलग सोच बन सकती है, भले ही घर की जरूरतें पूरी होती रहें।','Some family experiences may remain connected with personal reflection, faith or private understanding. If concerns are not always openly discussed, different views can develop even when the practical needs of the household continue to be met.')
 ]),
 'family_culture':('Jupiter',[
 ((1,4,5,9),'सीख, पारिवारिक मूल्यों और जीवन को समझने का तरीका आपस में जुड़ सकते हैं। आप परंपराओं को केवल निभाने की बजाय उनका अर्थ समझना चाह सकते हैं।','Learning, family values and your way of making sense of life are closely connected. Tradition may be meaningful to you when you understand its purpose rather than merely observing it. You may want inherited principles to fit your own judgement as you take on greater responsibility.'),
 ((2,7,11),'पारिवारिक मूल्यों की अभिव्यक्ति साझा फैसला लेने, संबंध निभाने और घर की जरूरत के साथ हो सकती है। अलग पीढ़ियों के विचारों का सामना होने पर आपको मूल्य और व्यवहार के बीच का अंतर समझना पड़ सकता है।','Family values may become most visible in decisions about relationships, resources and how people support each other. Different generations can share principles while disagreeing about how to put them into practice. The native’s experience may involve finding a workable place between those approaches.'),
 ((3,6,8,10,12),'परिवार की सीख का वास्तविक महत्व अलग परिस्थिति, जिम्मेदारी या मुश्किल अनुभव में समझ आ सकता है। सभी मान्यताओं को बिना सवाल स्वीकार करने के बजाय उनकी व्यावहारिक उपयोगिता से अपनी समझ बना सकते हैं।','The practical meaning of family teachings may become clearer through responsibilities and unfamiliar or difficult experiences. Rather than accepting every inherited view without question, you may gradually form a judgement about which principles remain useful in the circumstances in which you live.')
 ]),
 'money':('Jupiter',[
 ((1,5,9),'कमाई में ज्ञान, अनुभव या अपनी योग्यता की भूमिका खास है। लाभ का रास्ता समझकर काम करना और जल्दबाजी में किसी अवसर को पकड़ना दो अलग बातें हैं। इस कुंडली में दूर की सोच का महत्व दिखता है, लेकिन लाभ का निश्चित दावा नहीं है।','Knowledge, experience and your own judgement are important parts of the money theme. Recognising the potential value of an opportunity is different from having to seize it immediately. The reading favours the idea of building earning capacity over time, rather than assuming that any particular opportunity will generate wealth.'),
 ((2,4,11),'धन का उद्देश्य केवल कमाई बढ़ाना नहीं बल्कि अपने लिए सुरक्षित आधार बनाना भी हो सकता है। संसाधन मिलने और उन्हें लंबे समय तक संभालकर रखने की क्षमता दो अलग पहलू हैं। परिवार या घर से जुड़ी योजनाएं उनके उपयोग पर प्रभाव डाल सकती हैं।','Money may represent the prospect of security as much as the opportunity to increase earnings. Access to resources and the ability to retain them over a long period are separate questions. Home or family plans can influence how resources are used and whether the benefits of income growth last.'),
 ((3,6,10),'आमदनी का रास्ता संपर्क, रोज का काम, कौशल या सेवा के जरिए खुल सकता है। एक ही बड़ा लाभ मिलने की तुलना में लगातार काम से योग्यता और विश्वसनीयता बनना ज्यादा महत्वपूर्ण विषय है।','The route to earnings is read through communication, work, practical skills or service. Building competence and reliability through repeated work may be more significant than receiving a single exceptional gain. Income potential does not remove the need to account for the ordinary costs of maintaining that work.'),
 ((7,8,12),'धन के साथ साझा जिम्मेदारियां या आगे बढ़ने के लिए किए गए खर्च का संबंध दिखता है। कमाई और खर्च दोनों बढ़ना संभव है, इसलिए अच्छी आय का अर्थ अपने आप बड़ी बचत नहीं है। दूसरों के साथ पैसे की व्यवस्था या लंबी जरूरतें बचत पर असर डाल सकती हैं।','Money is connected with shared obligations and expenses associated with moving forward. Greater income can coexist with greater outgoings, so strong earning prospects do not automatically imply substantial accumulated savings. Shared financial arrangements or longer-term commitments are distinct factors that can affect how much of an improvement remains yours.')
 ]),
 'education':('Mercury',[
 ((1,3,5),'जिज्ञासा और जानकारी को अपने शब्दों में समझना सीखने के महत्वपूर्ण तरीके दिखते हैं। विषय को केवल याद करने से अधिक उसमें सवाल बनाने, उदाहरण खोजने और अपनी समझ जांचने में रुचि हो सकती है।','Curiosity and expressing ideas in your own words stand out in the approach to learning. Rather than memorising a topic without question, you may be more drawn to testing your understanding, finding examples and developing explanations. Study that allows some independence can be particularly engaging.'),
 ((2,4,7,11),'सीखने में बातचीत, उदाहरण और दूसरे व्यक्ति से समझने का अनुभव खास महत्व रख सकता है। ज्ञान केवल अकेले किताब पढ़ने से नहीं, उसे समझाने और किसी दूसरे की बात सुनने से भी आपकी समझ का हिस्सा बन सकता है।','Discussion, examples and learning from other people can have a particular role. Knowledge may become meaningful not only by reading alone but by explaining it and hearing a different interpretation. A suitable learning environment and the way information is presented can therefore affect your interest in a subject.'),
 ((6,8,12),'गहराई से किसी बात को जांचना, कठिन अवधारणा समझना और जानकारी में छिपे संबंध खोजने की रुचि हो सकती है। इस तरह की पढ़ाई में तेजी से उत्तर देना जरूरी नहीं; सही समझ विकसित करने में अधिक समय लग सकता है।','Examining difficult material, considering how an idea works and discovering hidden relationships within information can be engaging themes. Learning in this way does not necessarily mean answering quickly. Developing an understanding that survives unfamiliar examples may require considerable time and attention.'),
 ((9,10),'पढ़ाई और वास्तविक काम में संबंध महत्वपूर्ण दिखता है। ऐसी जानकारी जिसे किसी काम में लगाया जा सके या समस्या सुलझाने में मदद मिले, केवल प्रमाणपत्र या परीक्षा परिणाम से अधिक संतोष दे सकती है।','Education and practical work are closely connected here. Information that you can apply to a real task, use in a discussion or draw on to solve a problem may feel more satisfying than a qualification by itself. This supports a practical approach even when your subject requires extensive theory.')
 ]),
 'child_nature':('Jupiter',[
 ((1,5,9),'मार्गदर्शक के रूप में आप सीखने, सवाल पूछने और किसी युवा व्यक्ति के अपने विचार बनाने को महत्व दे सकते हैं। अपने अनुभव से ज्ञान देना और दूसरे व्यक्ति को खुद सीखने देना आपके संबंध में दो अलग लेकिन पूरक भूमिकाएं हैं।','As a guide, you may value learning, questions and the development of independent thinking. Passing on your experience and allowing a younger person to discover things themselves are separate but complementary roles. The chart describes your approach to guidance; it cannot establish the particular interests, talent or disposition of a child.'),
 ((2,4,7,11),'आपके देखभाल के अनुभव में परिवार का सहयोग और साथ बैठकर सीखना महत्वपूर्ण हो सकता है। बच्चों से मिलने वाला अपनापन केवल उनकी उपलब्धि से जुड़ा नहीं है; उनके साथ बिताया समय और ध्यान देना भी महत्व रख सकता है।','Family cooperation and learning together may be important in the way you look after children. The connection with younger people need not be defined by their achievements. Time, attention and the degree to which care is shared are important elements in the relationship. This is your experience, not a prediction of a child’s personality.'),
 ((3,6,8,10,12),'मार्गदर्शन आपके लिए वास्तविक समस्या सुलझाने और मुश्किल समय में सहयोग देने से जुड़ सकता है। किसी बच्चे या युवा व्यक्ति के लक्ष्य और अपने तय किए लक्ष्य में फर्क समझना खास महत्व रखता है।','Guidance may be closely tied to solving problems and helping during demanding circumstances. Your wish for a young person to succeed and that person’s own idea of success may not always correspond. This can make the distinction between support and control important in the way you look after children.')
 ]),
 'children':('Jupiter',[
 ((1,5,9),'बच्चों या युवाओं के साथ अपनी समझ और अनुभव साझा करना आपके लिए रुचिकर हो सकता है। उनकी पढ़ाई, जिज्ञासा और विचार विकसित होने के साथ आपके मार्गदर्शन की भूमिका बदल सकती है।','Sharing your experience with children or younger people may be especially meaningful. Your role as a guide can change as their learning, curiosity and independence develop. The indication is about your involvement in learning and care, not the arrival, sex or number of children.'),
 ((2,4,7,11),'देखभाल का अनुभव परिवार के संसाधन, साथ रहने की व्यवस्था और जिम्मेदारी बांटने से जुड़ा हो सकता है। बच्चों को समय देना और उनकी जरूरत के लिए व्यवस्था करना दो अलग पहलू हैं।','The caregiving experience is closely linked to the resources of the household, shared living arrangements and distribution of responsibilities. Providing practical arrangements and spending meaningful time with younger people are two distinct parts of the role. Neither establishes whether you have or will have children.'),
 ((3,6,8,10,12),'बच्चों या युवा लोगों के प्रति जिम्मेदारी काम, समय और दूसरे जीवन के अनुभवों के साथ जुड़ सकती है। देखभाल में कुछ काम नियमित रूप से करने होते हैं, जबकि कुछ जरूरतें पहले से दिखाई नहीं देतीं।','Responsibilities towards children or younger people may need to fit around work, time and other commitments. Some tasks associated with care are predictable; others arise unexpectedly. This reading describes the practical demands of caring or mentoring, not fertility or a child’s fate.')
 ]),
}

# Read another relevant natal house through its lord, explicitly recording its
# placement. This provides the counterpoint to the significator above even
# when it is neutral: pressure, independent effort, or support/resources.
DEEP_LINK={
 'mother':(2,[
 ((2,4,9,11),'घर और परिवार की उपलब्ध सुविधाएं मां के साथ आपके संबंध में सहयोग का रास्ता बन सकती हैं। यहां भावनात्मक जुड़ाव के साथ परिवार की सामान्य जरूरतें भी महत्व रखती हैं; केवल मां की सलाह या उनकी उपलब्धता से पूरा अनुभव तय नहीं होता।','Household and family resources can provide a route for supporting the maternal relationship. Alongside affection, ordinary needs of the wider family matter. Practical support, such as making time for each other, can matter as much as sharing advice or feelings.'),
 ((1,3,5,7,10),'घर और परिवार के फैसले आपके अपने काम, रुचि या दूसरे रिश्तों से जुड़े रह सकते हैं। मां के साथ संबंध में अपनी प्राथमिकता तय करना और परिवार की अपेक्षा समझना दो अलग विषय हो सकते हैं।','Family decisions may be tied to your own activities, interests or other relationships. Understanding family expectations and establishing your own priorities can become two separate themes in how you experience the maternal bond.'),
 ((6,8,12),'घर की सामान्य जरूरतों को पूरा करने में अलग मेहनत या निजी समय की मांग रहने पर मां से संबंध के लिए समय कम पड़ सकता है। रिश्ते का मूल्य और सहायता की वास्तविक व्यवस्था में फर्क रहेगा।','When household needs require extra effort or private time, you may have less time for your mother or caregiver. The value of that bond and the practical ability to provide support need not be the same.')
 ]),
 'father':(10,[
 ((1,3,5,9,10),'काम और जीवन की दिशा में बड़ों की सीख या उनके अनुभव का महत्व रह सकता है। यदि उनका चुना रास्ता आपके रास्ते से अलग हो तो भी अपने काम की जिम्मेदारी लेना उनकी सीख को अपने जीवन में रखने का एक तरीका हो सकता है।','Learning from elders may have a practical place in your work and direction in life. If their chosen path differs from yours, the experience of taking responsibility for your own work may still be one way of carrying their lessons forward.'),
 ((2,4,7,11),'आपके काम का परिवार के संसाधन, रहने की स्थिति या करीबी रिश्तों पर सीधा असर हो सकता है। पिता या मार्गदर्शक से जुड़ी अपेक्षाएं इस बात को प्रभावित कर सकती हैं कि आप किस तरह की प्रगति को सफल मानते हैं।','Your work can have implications for family resources, living arrangements or close relationships. Expectations associated with a father or mentor may have a bearing on the kind of progress you regard as successful, beyond what it personally means to you.'),
 ((6,8,12),'काम का रास्ता हमेशा एक जैसा न रहने पर बड़ों की उम्मीद और वास्तविक परिस्थिति में अंतर महसूस हो सकता है। अपना अनुभव और काम में बदलाव यह तय करने में भूमिका निभा सकते हैं कि पिता या मार्गदर्शक की सलाह आपके लिए कितनी उपयोगी है।','If your work takes an uneven path, the gap between an elder’s expectations and your actual circumstances can become more apparent. Your own experience of changing demands may influence which parts of paternal guidance you continue to find useful.')
 ]),
 'siblings':(11,[
 ((1,3,5,9,10),'साथियों या बड़े भाई-बहन से जुड़ी अपनी अपेक्षाओं में सीख, काम या अपनी योग्यता आगे बढ़ाने का विषय हो सकता है। सहायता केवल साधन बांटने से नहीं, एक-दूसरे के अनुभव से सीखने के रूप में भी दिखाई दे सकती है।','Expectations involving peers or older siblings may be linked to learning, work and developing competence. Support can take the form of sharing experience and introductions, not just sharing resources. Each person can follow their own path while remaining part of a wider network.'),
 ((2,4,7,11),'परिवार, साझा साधन और परिचय या संपर्क आपके भाई-बहनों से संबंध में महत्व रख सकते हैं। सहयोग का अनुभव किसी एक सदस्य पर अधिक निर्भर होने की तुलना में कई रिश्तों के बीच बन सकता है।','Family, shared resources and mutual contacts may have importance in sibling relationships. The experience of cooperation can develop across a wider network rather than depending only on one particular sibling. Expectations over shared resources may therefore need to be understood in that wider context.'),
 ((6,8,12),'दोस्ती या बड़े परिवार से मिलने वाली मदद अलग जिम्मेदारियों से प्रभावित हो सकती है। भाई-बहनों से जुड़ी अपेक्षा के साथ अपनी स्वतंत्र जरूरतों और वास्तविक उपलब्ध सहायता को समझना महत्वपूर्ण है।','Support available through friends or the wider family may be affected by separate obligations. Your expectations about siblings and the help actually available may not be identical, especially when other responsibilities require attention.')
 ]),
 'family':(4,[
 ((2,4,9,11),'घर की स्थिर व्यवस्था और परिवार की सामान्य सुविधाओं को बनाने के लिए सहयोग का विषय मजबूत दिखता है। फिर भी सुरक्षित घर होने और हर परिवारजन की भावना समझे जाने में अंतर है।','There is a constructive connection between the home environment and resources, wider guidance or cooperation. A stable home arrangement can provide a foundation for family life. Material comfort and whether each person feels emotionally understood remain separate questions, however.'),
 ((1,3,5,7,10),'घर का माहौल आपके निर्णय, काम, अपनी रुचियों या करीबी रिश्तों के साथ बदल सकता है। पारिवारिक समय और निजी समय को अलग रखने की जरूरत हो सकती है।','Your home environment may change alongside your choices, work, personal interests or close relationships. A sense of family stability can depend partly on whether there is room for individual plans as well as shared family life.'),
 ((6,8,12),'रहने की व्यवस्था और घर की जिम्मेदारी में अचानक जरूरत या निजी मेहनत का प्रश्न हो सकता है। परिवार की स्थिरता और आराम को बनाए रखने में अतिरिक्त ध्यान लग सकता है।','Maintaining the living arrangement can involve additional demands, changes or private effort. The household may require continued attention to feel stable and comfortable; affection among relatives is not a substitute for managing practical responsibilities.')
 ]),
 'family_culture':(4,[
 ((2,4,9,11),'घर में मूल्य और परंपरा केवल कही गई बात नहीं बल्कि परिवार के संसाधन और रोजमर्रा की व्यवस्था में भी दिखाई दे सकते हैं। जो व्यवहार आपको परिचित लगता है वह जरूरी नहीं कि हर दूसरे व्यक्ति के लिए भी स्वाभाविक हो।','Values and traditions may become visible not only in what the family says but in the use of household resources and everyday arrangements. Behaviour that seems familiar to you need not feel equally natural to someone from a different background.'),
 ((1,3,5,7,10),'परंपरा, परिवार के पुराने ढंग और अपना जीवन बनाने की इच्छा एक साथ रह सकती हैं। घर के तरीके निजी फैसले, रिश्ते या काम के चुनाव से प्रभावित होने पर पुरानी समझ नई परिस्थितियों के अनुसार बदल सकती है।','Family traditions and the wish to build an independent life can coexist. Familiar household practices may need to change as personal choices, relationships or work create new circumstances. A family’s influence can remain important even when its original routine is no longer followed exactly.'),
 ((6,8,12),'घर की जिम्मेदारियां और बदलती परिस्थितियां परिवार के मूल्यों की वास्तविक परीक्षा बन सकती हैं। कठिन समय में निभाए गए व्यवहार और केवल कहे गए आदर्शों में अंतर महसूस हो सकता है।','Changing circumstances and practical home obligations may test how family values translate into behaviour. There can be a difference between ideals expressed in ordinary times and the support actually provided when responsibilities become more demanding.')
 ]),
 'education':(4,[
 ((2,4,9,11),'पढ़ाई की गहराई और सीखने का वातावरण दोनों अलग पहलू दिखते हैं। अच्छा वातावरण, संसाधन या किसी बड़े की सहायता होने से कठिन विषय में टिके रहने का मौका मिल सकता है; विषय की कठिनाई का मतलब सीखने की क्षमता कम होना नहीं है।','Both the depth of study and the learning environment stand out as separate elements. A supportive setting, resources or guidance from someone experienced can provide the chance to persist with demanding material. The difficulty of a chosen subject is not by itself an indication of weak learning ability.'),
 ((1,3,5,7,10),'सीखने के माहौल का संबंध अपनी पहल, साथी, रुचि और काम की जरूरत से हो सकता है। किसी विषय को समझने में लगने वाला समय इस बात पर निर्भर कर सकता है कि उसे किस तरीके से समझाया गया और किस काम में लगाया जा रहा है।','The learning environment has a connection with initiative, peers, interests and the demands of work. The time taken to understand a subject may depend on how it is presented and how it relates to real tasks, rather than on examination performance alone.'),
 ((6,8,12),'पढ़ाई का नियमित माहौल और उपलब्ध समय हमेशा समान रूप से सहायक न रहने की संभावना है। कठिन विषय और पढ़ाई में बाधा दोनों अलग प्रश्न हैं; किसी एक में रुकावट से आपकी कुल क्षमता तय नहीं होती।','A regular learning environment and the time available for study may not always be equally supportive. Difficulty with subject matter and interruptions to study are separate problems; neither alone establishes your capacity to learn.')
 ]),
 'child_nature':(4,[
 ((2,4,9,11),'परिवार या घर से उपलब्ध सहारा आपके मार्गदर्शन के अनुभव को मजबूत कर सकता है। एक युवा व्यक्ति को सीखने का अवसर और अपने मन की बात कहने की जगह देना परिवार के सहयोग का अलग पहलू है।','Household and family support can provide a constructive basis for your caregiving role. Offering a young person learning opportunities and allowing them space to share their thoughts are distinct aspects of support; one cannot be assumed to follow from the other.'),
 ((1,3,5,7,10),'अपने काम, रुचि और दूसरे रिश्तों के बीच मार्गदर्शन के लिए समय निकालने की जरूरत हो सकती है। यह आपकी भूमिका का विषय है, न कि उस युवा व्यक्ति के जीवन की दिशा का निश्चित संकेत।','Time for guidance may need to fit around your own work, interests and other relationships. The question is how your role fits into the rest of your life, not a fixed indication of the path a child or younger person will follow.'),
 ((6,8,12),'देखभाल के लिए व्यवस्था बनाने में अतिरिक्त समय या सहयोग की जरूरत रह सकती है। अपनी जिम्मेदारी का अनुभव किसी बच्चे या युवा व्यक्ति की व्यक्तिगत योग्यता या उसकी रुचि को तय नहीं करता।','Organising care may involve extra time or help. Your own experience of responsibility cannot determine a child or young person’s abilities or personal interests.')
 ]),
 'children':(4,[
 ((2,4,9,11),'घर की स्थिरता, परिवार के सहयोग और सीखने के साधनों का देखभाल की भूमिका के साथ सकारात्मक संबंध दिखता है। साधन उपलब्ध होने और बच्चे की वास्तविक जरूरत समझने में फर्क है।','There is a constructive link between household stability, family cooperation, learning resources and the role of caregiving. Having resources available and understanding the needs of a particular young person remain different matters.'),
 ((1,3,5,7,10),'अपनी दिनचर्या, काम और रुचियों का तालमेल देखभाल की जरूरत के साथ बैठाना महत्वपूर्ण विषय बन सकता है। परिवार के भीतर जिम्मेदारी का तरीका इस अनुभव का व्यावहारिक हिस्सा है।','Fit between your own routine, work and interests and the requirements of care may be an important theme. The manner in which responsibilities are organised within a household is a practical part of the caregiving experience.'),
 ((6,8,12),'रहने की व्यवस्था और रोज की जरूरत को संभालने में कुछ अप्रत्याशित काम जुड़ सकते हैं। देखभाल के लिए सहायता उपलब्ध होने और उसकी जरूरत पड़ने का समय हमेशा एक जैसा नहीं हो सकता।','Unexpected tasks can arise in managing living arrangements and daily needs. The assistance available for caregiving and the time when that help is needed may not always correspond.')
 ]),
}

def _rule(F,key):
    h, related, sig, varga=SPEC[key]
    base=EXTRA.get(key,key)
    lord=F.lord(h)
    loc=F.h_of(lord)
    conclusion=next((hi,en) for hs,hi,en in MAP[base] if loc in hs)
    trace=[(f'{h} भाव के स्वामी {PLANET_HI[lord]} का स्थान {loc} भाव; स्थिति {F.P[lord]["dig"]}।',
            f'Lord of house {h}, {lord}, in house {loc}; dignity {F.P[lord]["dig"]}.')]
    body=[]
    occ=F.occ(h); asp=F.aspected_by(h)
    dig=F.P[lord]['dig']
    supported=dig in ('own','exalted','moolatrikona','friend','great friend') or any(p in occ+asp for p in ('Jupiter','Venus'))
    pressure=(loc in (6,8,12) and h not in (6,8,12)) or dig in ('debilitated','enemy','great enemy') or F.P[lord].get('combust',False) or any(p in occ+asp for p in ('Saturn','Mars','Rahu','Ketu'))
    if supported: body.append(BALANCE[base][0])
    if pressure: body.append(BALANCE[base][1])
    if not body: body.append(BALANCE[base][0] if dig not in ('debilitated','enemy','great enemy') else BALANCE[base][1])
    trace.append((f'स्वामी की बल-स्थिति {F.P[lord]["dig"]}; भाव में '+', '.join(PLANET_HI[p] for p in occ)+'; दृष्टि '+', '.join(PLANET_HI[p] for p in asp)+'.',
                  f'House {h} occupants: {", ".join(occ) or "none"}; aspects: {", ".join(asp) or "none"}. Lord dignity {F.P[lord]["dig"]}.'))
    candidates=[p for p in occ+[lord]+asp if p in DETAIL.get(base,{})]
    # Occupants take precedence, then primary lord, then direct aspects.
    if candidates:
        p=candidates[0]
        body.append(DETAIL[base][p])
        trace.append((f'{PLANET_HI[p]} का {h} भाव से सीधा संबंध।',f'{p} directly connected to house {h} by rulership, occupation or aspect.'))
    # Qualify the main conclusion using simultaneous direct chart indications.
    # In particular, do not mistake an occupational change indicator for a
    # simple assertion of weak career; distinguish skill from stability.
    if key=='career' and loc in (6,8,12) and 'Mercury' in occ:
        conclusion=('आपके लिए ऐसा काम ज्यादा उपयुक्त लगता है जिसमें उलझी हुई जानकारी समझना और समस्याओं का हल निकालना पड़े। नौकरी में स्थिरता और अपनी योग्यता बढ़ाना दो अलग विषय हैं; एक में रुकावट आए तो भी दूसरे को आगे बढ़ाएं।',
                    'Work that involves understanding complicated information and solving problems suits you better than repetitive work. Your career may take a few turns before you settle into a direction that makes good use of your skills.')
        vasc=F.c.varga('Asc',10)
        vh=(F.c.varga(lord,10)-vasc)%12+1
        vasp=[(vh+n-2)%12+1 for n in {'Mars':(4,7,8),'Saturn':(3,7,10),'Jupiter':(5,7,9)}.get(lord,(7,))]
        if 10 in vasp or vh==10:
            body=[('हिसाब, तकनीकी सहायता, जांच-पड़ताल या संचालन जैसे काम पर विचार करें। जल्द सफलता के बजाय नियमित अभ्यास और भरोसेमंद काम से अपनी पहचान बनाने पर जोर है। नियमित और तय जिम्मेदारियों वाला काम, जहां सीखने का अवसर भी मिले, एक व्यावहारिक शुरुआत हो सकती है।',
                   'Consider analysis, technical support, investigation or operations. The emphasis is on earning a reputation through dependable work and steady practice rather than quick success. A defined role with room to learn is a practical starting point.'),
                  ('काम की दिशा बदलने पर पहले से अनुभव और कौशल को संभालकर रखना जरूरी है। केवल पद या आय के आधार पर अपनी प्रगति न आंकें।',
                   'If your role changes, preserve the experience and skills you have already built. Do not measure progress by job title or earnings alone.')]
            trace.append((f'जन्म कुंडली में बुध 10वें भाव में, कर्मेश {PLANET_HI[lord]} {loc}वें भाव में; D10 में {vh}वें भाव से कर्म भाव पर सीधा संबंध।',
                          f'Mercury occupies the natal 10th; {lord}, the 10th lord, occupies natal house {loc}, and connects directly with the D10 10th from D10 house {vh}. Read skill and changing responsibilities together.'))
        if F.fn.get(lord)=='yogakaraka':
            body.append(('काम में बदलाव दिखना योग्यता कम होने का संकेत नहीं है। कठिन जिम्मेदारी को संभालने का अनुभव आगे विशेषज्ञता बन सकता है।',
                         'A change of work does not mean a lack of ability. Experience handling difficult responsibilities can become a basis for expertise.'))
            trace.append((f'{PLANET_HI[lord]} केंद्र और त्रिकोण दोनों का स्वामी है।',f'{lord} is a yogakaraka (lord of both an angle and a trine); occupation of natal house {loc} alone does not imply weak ability.'))
    if key=='money' and loc==11:
        gl=F.lord(11)
        gloc=F.h_of(gl)
        if F.P[gl]['dig'] in ('own','exalted','moolatrikona') and gloc in (1,5,9,11):
            conclusion=('इस कुंडली में धन का मुख्य विषय कमाई के रास्ते और उन्हें बचत में बदलना है। काम में पहचान, अनुभव और संपर्क बढ़ाने से आय के अवसरों का विस्तार होने की पारंपरिक संभावना दिखती है।',
                        'Your prospects for earning improve as you gain experience, build your reputation and develop useful professional contacts. Earning and keeping money are two different things for you.')
            body=[('यह आय की कोई गारंटी नहीं है। आमदनी बढ़ने पर भी खर्च का हिसाब और नियमित बचत जरूरी रहेगा; काम में बढ़त का लाभ तभी टिकेगा जब बचत भी साथ बढ़े।',
                   'Even when your income improves, unplanned expenses can reduce the benefit. Regular savings and a clear spending plan are more valuable than relying on a sudden financial gain.')]
            trace.append((f'धन भाव के स्वामी लाभ भाव में; लाभ भाव के स्वामी {PLANET_HI[gl]} का स्थान {gloc}, स्थिति {F.P[gl]["dig"]}।',
                          f'2nd lord in 11th; 11th lord {gl} in house {gloc}, dignity {F.P[gl]["dig"]}.'))
    if key=='relationships' and lord=='Saturn' and loc==7 and dig in ('own','exalted','moolatrikona'):
        conclusion=('रिश्ते में भरोसा और जिम्मेदारी आपके लिए ज्यादा मायने रखते हैं। आप ऐसा साथी पसंद कर सकते हैं जो मुश्किल समय में भी साथ निभाए।', 'Trust and commitment matter more to you than a relationship based only on excitement. You are likely to value a partner who stays dependable when life is difficult.')
        body=[('रिश्ते में स्थिरता धीरे-धीरे बन सकती है। जल्दबाजी में फैसले लेने के बजाय एक-दूसरे की जरूरतों और जिम्मेदारियों को समझना महत्वपूर्ण है।', 'A lasting bond may take time to build. Give everyday behaviour and shared responsibilities more attention than promises made at the beginning.')]
        if 'Moon' in occ and ('Rahu' in occ or 'Ketu' in occ):
            body.append(('भावनाओं के उतार-चढ़ाव और मन में बनी उम्मीदों से कभी-कभी गलतफहमी हो सकती है। किसी बात को मन में रखने के बजाय उसे शांति से कहना आपके रिश्ते के लिए मददगार रहेगा।','Feelings can run high, and expectations that are not discussed can lead to misunderstandings. If something is bothering you, say it calmly rather than assuming the other person already understands.'))
        trace.append(('सप्तम भाव का स्वामी शनि अपनी राशि में है; साथ के ग्रहों के प्रभाव को अलग से पढ़ें।','Saturn rules the 7th and occupies it in a strong dignity; read the other occupants alongside it.'))
    if key in DEEP_SIGNIFICATOR:
        sig_planet, rows = DEEP_SIGNIFICATOR[key]
        # Same subject from a genuinely independent natural signification.
        # Avoid a second account of the very same lord when it equals the
        # natural significator; a separate strength/contact rule below may apply.
        sh=F.h_of(sig_planet)
        if sig_planet!=lord:
            body.append(next((hi,en) for hs,hi,en in rows if sh in hs))
            trace.append((f'इस विषय के कारक {PLANET_HI[sig_planet]} {sh} भाव में हैं।',f'Natural significator for this theme: {sig_planet} occupies house {sh}.'))
    if key in ('mother','family') and 'Saturn' in F.occ(F.h_of('Moon')):
        if key=='mother':
            body.append(('मां से जुड़े अनुभव में स्नेह और कर्तव्य दोनों का वजन दिखता है। कभी अपने मन की बात जितनी सहजता से आप किसी दूसरे से कहते हैं, उतनी सहजता मां या देखभाल करने वाले व्यक्ति के साथ महसूस न हो। यह रिश्ता खराब होने की बात नहीं, बल्कि आपके अनुभव में भावनात्मक निकटता और जिम्मेदारी के साथ-साथ रहने का संकेत है।',
                         'Love and a sense of duty may both weigh heavily in your bond with your mother or caregiver. Feelings that you can easily express to someone else may be harder to put into words with a caregiver. This need not mean a difficult relationship. You may simply feel responsible for her even when expressing your feelings is not easy.'))
        else:
            body.append(('परिवार में अपनी जिम्मेदारी पहचानना आपके मन पर खास असर डाल सकता है। किसी समस्या को संभालने वाला व्यक्ति बने रहना और खुद को परिवार से सहारा लेने की इजाजत देना अलग अनुभव हैं; बाहर से व्यवस्थित दिखते घर में भी इन दोनों की जरूरत रहती है।',
                         'Your sense of family obligation may weigh particularly on your own feelings. Being someone who deals with practical problems and allowing yourself to receive care are different experiences. Even when a household appears well organised, the need for emotional connection remains.'))
        trace.append(('चंद्र और शनि एक ही राशि/भाव में हैं।','Moon and Saturn occupy the same house; read the native’s experience of emotion alongside duty.'))
    if key=='money':
        gain=F.lord(11); gd=F.P[gain]['dig']; gh=F.h_of(gain)
        # Avoid repeating the same 2L/11L relation: read the separate cost
        # channel when 11L has already been explicitly synthesised.
        expense=F.lord(12); exhouse=F.h_of(expense)
        if expense!=lord and expense!=gain and exhouse in (2,4,7,10,11,12):
            if exhouse==10:
                text=('काम की व्यवस्था बनाए रखने के लिए समय, उपकरण, लोगों या दूसरे जरूरी संसाधनों में खर्च का विषय भी जुड़ा है। यह उस धन से अलग है जो पहले से उपलब्ध है। आय बढ़ने पर भी काम की लागत और हाथ में बचने वाली रकम अलग रह सकती हैं।','Your work may also involve ongoing costs: time, equipment, people and other resources. These costs are separate from the savings you already have. Even if income improves, the costs of sustaining that work and the amount retained may move differently.')
            elif exhouse in (2,11):
                text=('कमाई और खर्च के बीच संबंध सीधे दिखता है। उपलब्ध आमदनी के साथ नियमित खर्च या साझा प्रतिबद्धता बढ़ सकती है; कुल आमदनी की तुलना में हाथ में बचने वाली रकम अलग परिणाम दे सकती है।','Earnings and outgoings appear closely linked. Regular expenses or commitments can rise with available income, so total earnings and retained money may give quite different pictures of financial progress.')
            elif exhouse in (4,7):
                text=('घर या साझा रिश्तों की जिम्मेदारी पैसे के उपयोग में अलग भूमिका रखती है। अपनी आमदनी के बावजूद कुछ फैसले दूसरों की जरूरत और साझा व्यवस्था से प्रभावित हो सकते हैं।','Home or partnership commitments play a separate role in how money is used. Regardless of personal earnings, some financial decisions may be shaped by other people’s needs and the arrangements you share.')
            else:
                text=('कुछ खर्च निजी जरूरत, सुविधा या परिस्थिति से जुड़े रह सकते हैं और उनका लाभ तुरंत दिखाई देना जरूरी नहीं है। आय और खर्च दोनों का अलग अनुभव रह सकता है।','Some expenses may relate to private requirements, comfort or circumstances whose benefit is not immediately apparent. Earnings and expenditure can have quite separate roles in your experience.')
            body.append(text)
            trace.append((f'व्यय भाव के स्वामी {PLANET_HI[expense]} का स्थान {exhouse} भाव।',f'Expense channel: the 12th lord {expense} occupies house {exhouse}.'))
    if key=='spouse' and 'Moon' in occ and ('Rahu' in occ or 'Ketu' in occ):
        body.append(('भावनात्मक समझ के साथ आपकी अपेक्षाओं में उतार-चढ़ाव या नए अनुभवों की चाह दिखाई दे सकती है। इसलिए आकर्षण और साथ निभाने की क्षमता को एक ही बात न समझें। आपकी जरूरत समय के साथ बदल सकती है; इससे साथी के वास्तविक व्यवहार या चरित्र पर निष्कर्ष नहीं निकलता।',
                     'Emotional understanding may coexist with changing expectations or a desire for new experiences. Attraction and practical compatibility are different considerations for you. Your needs in a relationship can evolve over time; this does not establish the actual behaviour or character of a partner.'))
        trace.append(('सप्तम भाव में चंद्र और राहु/केतु हैं।','Moon and a node occupy the 7th house; the interpretation concerns the native’s expectations rather than the partner’s character.'))
    if key in DEEP_LINK:
        h2, rows=DEEP_LINK[key]
        p2=F.lord(h2); at=F.h_of(p2)
        body.append(next((hi,en) for hs,hi,en in rows if at in hs))
        trace.append((f'पूरक विषय: {h2} भाव के स्वामी {PLANET_HI[p2]} {at} भाव में।',f'Complementary theme: house {h2} lord {p2} occupies house {at}.'))
    if key in SECONDARY and key not in DEEP_LINK:
        sh, places, detail=SECONDARY[key]
        sl=F.lord(sh); at=F.h_of(sl)
        if at in places:
            body.append(detail)
            trace.append((f'{sh} भाव का स्वामी {PLANET_HI[sl]} {at} भाव में।',f'Additional theme: house {sh} lord {sl} in house {at}, linking these life areas.'))
    # Varga is a secondary check, not an independent event predictor. Do not
    # imply absence of adverse factors when dignity is weak or mixed.
    if varga:
        vdig=F.c.varga_dignity(lord,varga)
        if vdig in ('own','exalted','moolatrikona'):
            trace.append((f'D{varga} में {PLANET_HI[lord]} {vdig}।',f'D{varga}: {lord} dignity {vdig}; corroborates the constructive theme.'))
        elif vdig in ('debilitated','enemy','great enemy'):
            if BALANCE[base][1] not in body: body.append(BALANCE[base][1])
            trace.append((f'D{varga} में {PLANET_HI[lord]} {vdig}।',f'D{varga}: {lord} dignity {vdig}; qualifies the constructive indication.'))
    return conclusion,body,trace

PERIOD_TEXT = {
 'family_culture':(('घर और पारिवारिक अपेक्षाओं पर बातचीत का अवसर हो सकता है।','Home life and family expectations may come into focus.'),('जिम्मेदारी और अपनी सीमाओं के बारे में शांत बातचीत करें।','Discuss responsibilities and personal boundaries calmly.')),
 'spouse':(('साथी या साझेदारी से जुड़ी अपनी जरूरतों को समझने का विषय सक्रिय हो सकता है।','Understanding what you need from a partnership may come into focus.'),('अपेक्षाओं में फर्क हो तो स्पष्ट बात करने का समय रखें।','Set aside time to discuss differing expectations.')),
 'marriage':(('विवाह या साझेदारी के बारे में अपनी वर्तमान स्थिति और साझा योजनाओं पर विचार करें।','Reflect on your current relationship circumstances and any shared plans.'),('व्यावहारिक जिम्मेदारियों और मतभेदों पर समय लेकर बात करें।','Take time to discuss practical responsibilities and disagreements.')),
 'child_self':(('बच्चे के अनुभव और रुचि पर ध्यान दें।','Pay attention to the child’s experiences and interests.'),('उम्र के अनुसार सहायता दें।','Offer age-appropriate support.')),
 'child_nature':(('युवाओं को सीखने और अपनी रुचि समझने में सहयोग दें।','Support younger people in learning and discovering their interests.'),('उनकी तुलना दूसरों से करने के बजाय जरूरत के अनुसार सहयोग करें।','Offer support according to their needs rather than comparing them with others.')),

 'mother':(('मां या देखभाल करने वाले व्यक्ति से बातचीत और साथ का समय महत्वपूर्ण हो सकता है।','Time and conversation with your mother or caregiver may come into focus.'),('घर की अलग जरूरतों के लिए धैर्य और समय रखें।','Allow patience and time for different needs at home.')),
 'father':(('पिता या मार्गदर्शक की सलाह और अपने निर्णयों पर विचार करें।','Consider guidance from your father or a mentor alongside your own judgement.'),('अलग राय होने पर समय लेकर चर्चा करें।','Allow time for discussion if opinions differ.')),
 'siblings':(('भाई-बहन या करीबी साथियों के साथ संपर्क बढ़ाना उपयोगी हो सकता है।','Reconnecting with siblings or close peers may be worthwhile.'),('व्यस्तता के कारण बातचीत टलती रहे तो समय निकालें।','Make time to talk if competing responsibilities keep postponing conversations.')),

 'friends':(('साझा रुचियों और दोस्ती को समय दें।','Make time for friendships and shared interests.'),('दोस्तों के साथ मतभेद के समय बात करके हल खोजें।','Talk things through when differences arise with friends.')),
 'career':(('काम में नई जिम्मेदारी, कौशल या भूमिका पर ध्यान देने का समय हो सकता है।','Work, new responsibilities or skill development may deserve attention.'),('काम में बदलाव या अतिरिक्त दबाव होने पर समय लेकर फैसले करें।','Take time over decisions if work changes or responsibilities increase.')),
 'money':(('कमाई और बचत की योजना की समीक्षा करना उपयोगी हो सकता है।','Reviewing your income and savings plans is worth considering.'),('खर्च और साझा देनदारियों पर विशेष ध्यान दें।','Pay particular attention to expenses and shared commitments.')),
 'relationships':(('बातचीत और साझा योजनाओं के जरिए संबंध को मजबूत करने पर ध्यान दें।','Focus on strengthening relationships through communication and shared plans.'),('अलग अपेक्षाओं या तनाव को बातचीत से स्पष्ट करने का समय हो सकता है।','This may be a time to discuss differing expectations or tension.')),
 'family':(('परिवार के साथ समय और साझा जिम्मेदारियां मुख्य विषय हो सकते हैं।','Family time and shared responsibilities may be important themes.'),('परिवार की अतिरिक्त जरूरतों के लिए समय और सहायता की योजना बनाएं।','Plan time and support for any additional family needs.')),
 'education':(('नया विषय सीखने या अभ्यास को आगे बढ़ाने पर ध्यान दिया जा सकता है।','New learning or sustained practice may deserve attention.'),('कठिन विषयों को छोटे हिस्सों में बांटकर अभ्यास करने का समय हो सकता है।','This may be a time to work through difficult material in smaller steps.')),
 'property':(('रहने की व्यवस्था और घर की प्राथमिकताओं पर विचार उपयोगी हो सकता है।','Reviewing living arrangements and home priorities is worth considering.'),('रखरखाव या साझा जिम्मेदारी के विषयों पर समय से बात करें।','Discuss maintenance or shared obligations in good time.')),
 'travel':(('नई जगहों या नए अनुभवों पर विचार हो सकता है।','New places or unfamiliar experiences may come into focus.'),('यात्रा की योजना में बदलाव और देरी की गुंजाइश रखें।','Allow room for changes and delays in travel plans.')),
 'conflicts':(('बातचीत और तथ्य जुटाकर किसी समस्या को संभालने पर ध्यान दें।','Focus on handling problems through discussion and gathering facts.'),('बढ़ते मतभेद में निष्पक्ष सहायता लेने में देरी न करें।','Do not delay seeking impartial help if disagreements escalate.')),
 'mind':(('मन की शांति के लिए समय और संबंधों पर ध्यान उपयोगी हो सकता है।','Make space for yourself and for supportive relationships.'),('बढ़ती जिम्मेदारी के बीच आराम और बात करने का समय रखें।','Allow time to rest and talk amid increasing responsibilities.')),
 'personality':(('अपने निर्णय और प्राथमिकताएं समझने पर ध्यान दिया जा सकता है।','Your own decisions and priorities may come into focus.'),('दूसरों की अपेक्षाओं के बीच अपनी जरूरतों को समझें।','Consider your own needs amid other people’s expectations.')),
 'spirituality':(('सीख, सेवा या आत्मचिंतन पर समय देना उपयोगी हो सकता है।','Learning, service or reflection may deserve time.'),('अनुत्तरित सवालों को सहजता से स्वीकार करें।','Allow room for questions that have no immediate answers.')),
 'health':(('आराम और सामान्य स्वास्थ्य देखभाल की दिनचर्या को याद रखें।','Remember regular rest and ordinary preventive care.'),('व्यस्तता में अपने आराम का समय सुरक्षित रखें।','Protect time for rest during busy periods.')),
 'children':(('सीखने और देखभाल के लिए समय देने का विषय महत्वपूर्ण हो सकता है।','Time for learning and caregiving may come into focus.'),('देखभाल की जिम्मेदारियों में मदद लें और सीमाएं तय करें।','Seek support and set boundaries around caregiving responsibilities.')),
}
def _periods(F,key,now,status='unspecified'):
    if F.child or key in ('health','children','child_nature','child_self','spouse','marriage'): return []
    if key in ('marriage','spouse') and status in ('separated','divorced','widowed'): return []
    h, related, sig, _ = SPEC[key]
    base=EXTRA.get(key,key)
    end=now+dt.timedelta(days=3653)
    candidates=[]
    for k,(a,b) in F.T.items():
        if len(k)!=2 or b<=now or a>=end: continue
        md,ad=k
        def ties(p):
            return set(F.owns(p)+[F.h_of(p)]) & set(related)
        adtie=ties(ad)
        mdtie=ties(md)
        # Direct connection to primary subject OR an explicit double link.
        if h not in adtie and not (adtie and (h in mdtie or ad in sig)):
            continue
        difficult=F.P[ad]['dig'] in ('debilitated','enemy','great enemy') or F.P[ad].get('combust',False) or F.h_of(ad) in (6,8,12)
        if ad not in ('Rahu','Ketu') and F.fn.get(ad)=='malefic': difficult=True
        text=PERIOD_TEXT[base][int(difficult)]
        if key=='relationships':
            if status=='married':
                text=(('वर्तमान विवाह में बातचीत और साझा जिम्मेदारियों पर ध्यान देने का समय हो सकता है।','Communication and shared responsibilities in your present marriage may deserve attention.') if not difficult else
                      ('वर्तमान संबंध में जिम्मेदारी या अलग अपेक्षा पर शांति से बात करने के लिए समय रखें।','Make time to discuss responsibilities or differing expectations in your present relationship calmly.'))
            elif status=='unmarried':
                text=(('यदि संबंध में रुचि है, तो अपनी जरूरतों और साझा मूल्यों को समझना उपयोगी हो सकता है।','If you are interested in a relationship, understanding your needs and shared values may be useful.') if not difficult else
                      ('साझेदारी का विचार हो तो अपेक्षाओं और सीमाओं पर स्पष्ट बात करें।','If considering a partnership, be clear about expectations and boundaries.'))
            elif status in ('separated','divorced','widowed'):
                text=('वर्तमान में अपनी जरूरतों, सीमाओं और भरोसेमंद सहारे पर ध्यान दें।','Focus on your present needs, boundaries and trusted support.')
        # Emphasise the actual natal interpretation in the strongest direct
        # interval so technical-career vs public-facing career differs.
        if key=='career' and h in F.owns(ad):
            detail=DETAIL['career'].get(ad)
            if detail:
                text=detail if not difficult else (detail[0]+' '+text[0],detail[1]+' '+text[1])
        tr=(f'{PLANET_HI[md]}–{PLANET_HI[ad]} दशा; सक्रिय भाव {", ".join(map(str,sorted(adtie)))}।',
            f'Vimshottari {md}–{ad}; sub-period connected to house(s) {", ".join(map(str,sorted(adtie)))}.')
        priority=3 if h in adtie else 2 if h in mdtie else 1
        candidates.append(dict(start=a,end=b,text=text,trace=tr,priority=priority))
    return sorted(candidates,key=lambda p:p['start'])

def plain_topic(F,key,now=None,marital_status=None):
    """Return bilingual plain reading and separate evidence for one topic."""
    key=_actual_key(F,key)
    now=now or F.now
    conclusion,body,trace=_rule(F,key)
    status=marital_status or getattr(F,'marital_status','unspecified')
    if key=='marriage':
        body.append(STATUS_TEXT.get(status,STATUS_TEXT['unspecified']))
    if key in ('spouse','marriage'):
        if key=='spouse':
            body.append(('यह आपके संबंध की जरूरतों की व्याख्या है। दूसरे व्यक्ति का स्वभाव जानने के लिए उनके वास्तविक व्यवहार और उनकी अपनी जानकारी जरूरी है।','This describes what you may need in a relationship, not the personality of another person. Their real behaviour and their own information matter.'))
    if key in ('children','child_nature'):
        body.append(('यह आपके देखभाल और मार्गदर्शन के अनुभव की व्याख्या है। इससे बच्चे का लिंग, संख्या, जन्म या निजी स्वभाव तय नहीं होता।','This describes the way you look after children and guidance. It cannot determine a child’s sex, the number of children, a birth or an individual child’s nature.'))
    return dict(conclusion=conclusion,body=body,trace=trace,periods=_periods(F,key,now,status))
