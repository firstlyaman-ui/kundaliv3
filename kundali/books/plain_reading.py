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
((1,3,5), 'अपने फैसले खुद लेने और मुश्किल काम में भी कोई रास्ता खोजने की रुचि दिखती है। एक ही तरीके पर टिकने के बजाय नया तरीका आजमाना आपके लिए सहज हो सकता है।', 'You may prefer to take a decision yourself rather than wait for someone else. If the first way of doing a job fails, you are likely to look for another.'),
((2,4,7,11), 'अपने करीबी लोगों की राय और उनका साथ आपके फैसलों पर असर डाल सकता है। कभी अपनी पसंद से पहले घर की जरूरत या किसी प्रिय व्यक्ति की बात सोच सकते हैं।', "The people close to you may have a strong influence on your decisions. At times you may consider a family need or a loved one's wishes before your own preference."),
((6,8,12), 'मुश्किल आने पर अपने तरीके से हल निकालने की कोशिश कर सकते हैं। बाहर से सब ठीक दिखाई देने पर भी मन में कई बातें चल सकती हैं।', 'When something goes wrong, you may try to resolve it in your own way. You can appear to be managing well even while a number of concerns are on your mind.'),
((9,10), 'कुछ नया सीखने या कोई जिम्मेदारी मिलने पर आपकी सक्रियता बढ़ सकती है। काम का उद्देश्य समझ में आए तो उसमें मन लगने की संभावना अधिक है।', 'A new subject or responsibility may bring out your energy. You are more likely to put your heart into a task when you understand why it matters.')],
'mind': [
((1,4,5), 'घर का माहौल, अपना समय और रुचि का काम मन पर असर डाल सकता है। जब इन तीनों में जगह मिलती है, तो छोटी परेशानियों को संभालना आसान हो सकता है।', 'The atmosphere at home, time alone and an enjoyable activity may affect your state of mind. When there is room for all three, ordinary worries may be easier to handle.'),
((2,7,11), 'करीबी लोगों के बोलने का तरीका मन पर गहरा असर डाल सकता है। कभी बात छोटी होती है, लेकिन उसके कहने का ढंग लंबे समय तक याद रह सकता है।', 'The way someone close to you speaks may matter as much as what they say. A small remark can sometimes stay on your mind for a long time.'),
((3,6,10), 'काम पूरा करने से संतोष मिल सकता है। व्यस्तता बढ़ने पर खाली समय में भी काम की चिंता चलती रहे, तो आराम करना कठिन हो सकता है।', 'Finishing a task may give you real satisfaction. When work gets busy, however, it can be hard to switch off even after the working day ends.'),
((8,9,12), 'किसी बात को समझने के लिए अकेले सोचने का समय पसंद हो सकता है। हर उलझन उसी समय किसी दूसरे से कहना सहज नहीं लगेगा।', 'You may need time on your own to understand what you are feeling. It may not be easy to explain a concern to somebody else straight away.')],
'career': [
((1,3,5), 'ऐसे काम में रुचि बढ़ सकती है जहां अपनी सोच, कौशल और पहल का इस्तेमाल हो। केवल तय निर्देश दोहराने वाला काम उतना संतोष नहीं देगा।', 'You may enjoy work that allows you to use your judgement, skills and initiative. A job consisting only of repeated instructions may feel less rewarding.'),
((2,11), 'काम में पहचान बनाने, लोगों से संपर्क रखने और कमाई बढ़ाने पर जोर दिखता है। उपयोगी संबंध और काम के ठोस नतीजे दोनों आगे बढ़ने में भूमिका निभा सकते हैं।', 'Recognition, professional contacts and earnings are closely connected in this reading. Good relationships and tangible results may both play a part in your progress.'),
((4,7), 'ग्राहकों, कर्मचारियों या साधनों की जिम्मेदारी वाला काम उपयुक्त हो सकता है। केवल अपना हिस्सा पूरा करने के बजाय दूसरों की जरूरत भी संभालनी पड़ सकती है।', 'Work involving customers, staff or resources may suit you. Such a role requires more than finishing your own tasks; you also have to understand what others need.'),
((6,8,12), 'समस्या सुलझाने, जांच-पड़ताल या बदलाव संभालने वाला काम रुचिकर हो सकता है। नौकरी बदलने जैसी परिस्थिति में पहले से सीखा कौशल काम आ सकता है।', 'You may find work involving investigation, problem-solving or managing change more engaging. If your role changes, the skills you have already learned may be your most useful asset.'),
((9,10), 'विशेषज्ञता, फैसले लेने और जिम्मेदारी बढ़ाने वाले काम की ओर रुचि दिखती है। केवल पद के बजाय काम समझने और उसे अच्छी तरह चलाने में संतोष मिल सकता है।', 'You may be drawn to work that calls for expertise, decisions and increasing responsibility. Knowing how to run a job well may matter more than the title alone.')],
'money': [
((1,3,5), 'कमाई बढ़ाने में अपने कौशल और मेहनत की भूमिका दिखती है। ऐसे काम की तरफ ध्यान जा सकता है जिसमें अनुभव के साथ अपनी योग्यता का बेहतर उपयोग हो।', 'Your skills and effort are central to earning. You may look for work where increasing experience lets you make better use of what you know.'),
((2,11), 'कमाई के साथ बचत का भी संबंध दिखाई देता है। आमदनी बढ़ने पर कितना पैसा हाथ में टिकता है, यह अलग से देखना उपयोगी रहेगा।', 'Earning and saving are closely connected here. When income rises, it is worth looking separately at how much actually remains after expenses.'),
((4,7), 'घर, साझा खर्च और दूसरे लोगों के साथ लेन-देन का पैसे पर असर दिखता है। अपनी आमदनी के बावजूद घरेलू फैसलों को साथ लेकर चलना पड़ सकता है।', 'Home, shared expenses and dealings with others may affect your finances. Even with income of your own, household decisions may influence how it is used.'),
((6,8,12), 'बजट में नियमित खर्च के अलावा अचानक जरूरतें भी जगह ले सकती हैं। कमाई ठीक होने पर भी बचत उतनी तेजी से बढ़े, यह जरूरी नहीं।', 'Unexpected needs may take up part of the budget alongside regular expenses. Even if earnings are satisfactory, savings may not grow at the same pace.'),
((9,10), 'ज्ञान, अनुभव और काम में आगे बढ़ने के साथ आमदनी के नए रास्ते बनने की संभावना देखी जाती है। लाभ अपने आप मिलने का दावा नहीं है।', 'The traditional reading links earning opportunities to learning, experience and progress at work. It does not imply that an opportunity automatically produces profit.')],
'relationships': [
((1,5,7), 'करीबी रिश्ते में अपनी पसंद, अपनापन और साथ का समय महत्वपूर्ण हो सकता है। रिश्ता मजबूत होने पर भी अपने निर्णय की जगह चाह सकते हैं।', 'Affection, personal choice and time together may matter in a close relationship. Even in a strong bond, you may want room to make your own decisions.'),
((2,4,11), 'घर की जरूरत, परिवार और साझा भविष्य की योजनाओं का रिश्ते पर असर दिखता है। भावनाओं के साथ व्यावहारिक सहमति भी जरूरी रह सकती है।', 'Home life, family and plans for the future may affect your closest relationship. Alongside affection, being able to agree on practical matters is important.'),
((3,9,10), 'रिश्ते में खुलकर बात करना और जीवन की दिशा पर सहमति खास मायने रख सकती है। दूसरे व्यक्ति के काम और विचार को समझना भी महत्वपूर्ण है।', "Open conversation and agreement about the direction of life may matter particularly to you. Understanding the other person's work and views is part of that."),
((6,8,12), 'जिम्मेदारियों या मन में रखी बातों से कभी रिश्ते में दूरी महसूस हो सकती है। परेशानी का कारण हमेशा बड़ा विवाद नहीं होता; रोज की अनकही अपेक्षाएं भी असर डाल सकती हैं।', 'Daily duties or unspoken worries may sometimes make a relationship feel distant. The cause need not be a major argument; ordinary expectations left unsaid can also matter.')],
'family': [
((1,2,4,5), 'घर के लोगों के साथ समय और उनकी जरूरतों की जिम्मेदारी आपके लिए खास मायने रख सकती है। अपनी सुविधा से पहले परिवार की बात सोचने की प्रवृत्ति भी हो सकती है।', 'Time with family and responsibility for their needs may matter greatly to you. Sometimes you may put a family concern before your own convenience.'),
((3,7,11), 'परिवार में सहयोग बनाए रखने के लिए बातचीत और संपर्क जरूरी दिखते हैं। एक-दूसरे से कम मिल पाने पर भी संबंध निभाने की जरूरत रह सकती है।', 'Conversation and regular contact may be important for keeping family ties strong. Even when you cannot meet often, keeping up those relationships can matter.'),
((6,8,12), 'परिवार की कठिन जरूरतें कभी अतिरिक्त समय या मेहनत मांग सकती हैं। हर समस्या खुद हल करने की कोशिश में अपनी जरूरतें पीछे न छूटें।', 'Difficult family needs may sometimes demand extra time or effort. Trying to deal with everything yourself can leave little room for your own needs.'),
((9,10), 'बड़ों की सलाह और काम की जिम्मेदारी घर के फैसलों पर असर डाल सकती है। अपनी सोच और पारिवारिक अपेक्षाओं दोनों को साथ लेकर चलना पड़ सकता है।', 'Advice from elders and duties at work may shape decisions at home. You may have to balance your own judgement with what your family expects.')],
'education': [
((1,3,5), 'केवल याद करने के बजाय खुद सवाल पूछकर या अभ्यास करके सीखने में रुचि हो सकती है। नए विषय को छोटे उदाहरण से शुरू करना उपयोगी रहेगा।', 'You may learn more readily by asking questions and trying things than by memorising them. A small practical example can be a useful way into a new subject.'),
((2,4,7,11), 'शांत जगह, समझाने वाला शिक्षक और साथ में अभ्यास पढ़ाई में मदद कर सकते हैं। किसी विषय में दिलचस्पी उसके पढ़ाने के तरीके से भी बदल सकती है।', 'A quiet setting, a teacher who explains well and practice with others may help. Your interest in a subject can also depend on how it is taught.'),
((6,8,12), 'कुछ कठिन विषय समझने पर एक से ज्यादा कोशिश करनी पड़ सकती है। छोटे हिस्सों में नियमित अभ्यास करने से समझ बनाने में मदद मिल सकती है।', 'Some difficult subjects may take more than one attempt to understand. Regular practice in smaller parts can help you build that understanding.'),
((9,10), 'पढ़ाई में गहराई से किसी बात को समझकर उसे वास्तविक काम में लगाने की रुचि दिखती है। केवल प्रमाणपत्र की तुलना में सीख का उपयोग भी मायने रख सकता है।', 'You may enjoy studying a subject in depth and using it in real work. What you can do with what you have learned may matter as much as the certificate.')],
'property': [
((1,2,4,11), 'सुविधाजनक और स्थिर घर बनाने की इच्छा आपके फैसलों में जगह ले सकती है। घर केवल निवेश नहीं, रोज के जीवन का आधार भी है।', 'A comfortable, stable home may be important to your decisions. For you it may be more than an investment; it is also the base of everyday life.'),
((3,5,9,10), 'काम या पढ़ाई की जरूरत बदलने पर रहने की व्यवस्था बदलने का विचार आ सकता है। स्थान चुनते समय सुविधा और जिम्मेदारी दोनों की भूमिका रह सकती है।', 'A change in work or studies may bring thoughts of living somewhere else. Convenience and commitments may both influence the choice of location.'),
((6,7,8,12), 'घर या संपत्ति के फैसलों में साझा खर्च, रखरखाव और शर्तों को समझना जरूरी दिखता है। केवल खरीद की बात नहीं, उसे संभालने की जिम्मेदारी भी मायने रखती है।', 'Decisions about home or property may involve shared expenses, maintenance and agreed terms. The responsibility of keeping a property matters alongside acquiring it.')],
'travel': [
((1,3,5,9,12), 'नई जगह देखने, पढ़ाई या अनुभव बढ़ाने के लिए यात्रा में रुचि हो सकती है। परिचित जगह से बाहर निकलकर अलग तरह का काम सीखने का विचार आ सकता है।', 'You may enjoy travel for new places, study or broader experience. Being away from familiar surroundings can offer a chance to learn a different way of doing things.'),
((2,4,7,11), 'करीबी लोगों से मिलने या परिवार की जरूरत के कारण यात्रा की प्रेरणा हो सकती है। जगह से ज्यादा वहां मिलने वाला साथ मायने रख सकता है।', 'Family needs or visiting people close to you may be a reason to travel. The people you meet can matter as much as the destination.'),
((6,8,10), 'यात्रा का बड़ा कारण काम या जिम्मेदारी हो सकती है। सभी यात्राएं आराम के लिए हों, यह जरूरी नहीं।', 'Work or personal responsibilities may be a major reason for travel. Not every trip is necessarily one taken for leisure.')],
'conflicts': [
((1,3,5,10), 'मतभेद में जल्दी कोई हल निकालने की इच्छा हो सकती है। जवाब तुरंत देने के बजाय पूरी बात सुन लेने से स्थिति को ठीक से समझना आसान होगा।', 'In a disagreement you may want to find a solution quickly. Hearing the whole account before replying can make the situation easier to understand.'),
((2,4,7,11), 'जब विवाद में करीबी लोग हों, तो उनकी जरूरत और अपनी राय के बीच फैसला करना कठिन हो सकता है। बात का हल और संबंध बनाए रखना दो अलग जरूरतें हैं।', 'When a disagreement involves people close to you, deciding between their needs and your own view may be difficult. Solving a problem and preserving a relationship are separate tasks.'),
((6,8,9,12), 'जटिल मतभेदों को सुलझाने में समय और निष्पक्ष सलाह की जरूरत महसूस हो सकती है। हर सवाल का जवाब उसी दिन मिलने की उम्मीद न रखें।', 'Complicated disagreements may take time and impartial advice. It may not be possible to settle every question on the same day.')],
'spirituality': [
((1,3,5,9), 'अपने अनुभव और सवालों के आधार पर आस्था समझने की रुचि हो सकती है। किसी परंपरा का अर्थ जानना उसे निभाने जितना महत्वपूर्ण लग सकता है।', 'You may prefer to understand faith through experience and questions. Knowing the meaning of a tradition can matter as much as observing it.'),
((2,4,7,11), 'परिवार की परंपरा और साथ मिलकर किए गए सार्थक काम से जुड़ाव महसूस हो सकता है। आस्था का अनुभव रोज के व्यवहार में भी दिखाई दे सकता है।', 'Family traditions and meaningful work alongside others may give you a sense of belonging. Faith may find expression in everyday behaviour too.'),
((6,8,10,12), 'कठिन अनुभव, सेवा और जिम्मेदारी जीवन के अर्थ पर सोचने की वजह बन सकते हैं। हर सवाल का तुरंत उत्तर मिलना जरूरी नहीं।', 'Difficult experiences, service and responsibility may give you reason to reflect on what matters. Not every question needs an immediate answer.')],
'health': [
((1,2,4,5), 'आराम, भोजन और नियमित दिनचर्या को जगह देना इस वाचन का सामान्य विषय है। शरीर में कोई परेशानी हो तो वास्तविक लक्षणों और डॉक्टर की सलाह को महत्व दें।', 'Rest, meals and routine are everyday considerations in this reading. If you experience symptoms, rely on what you observe and on medical advice.'),
((3,6,10,11), 'व्यस्त रहने पर आराम का समय कम पड़ सकता है। इस वाचन से बीमारी या उसकी उम्र निर्धारित नहीं की जा सकती।', 'Rest can be squeezed out when life gets busy. This reading cannot identify an illness or the age at which it might occur.'),
((7,8,9,12), 'कार्यक्रम बदलने या दूसरों की देखभाल के बीच अपने आराम की जरूरत नजरअंदाज हो सकती है। स्वास्थ्य का फैसला कुंडली नहीं, वास्तविक देखभाल और जांच से करें।', 'Changing schedules or caring for other people can leave little time for your own rest. Base health decisions on actual care and examination, not this chart.')],
'children': [
((1,3,5,9), 'बच्चों को सीखने, सवाल पूछने और अपनी रुचि खोजने में साथ देना आपके लिए मायने रख सकता है। उनसे अपने तय रास्ते पर चलने की उम्मीद रखने के बजाय उनके अनुभव सुनना उपयोगी है।', 'You may enjoy helping children learn, ask questions and discover interests of their own. Listening to their experiences can matter more than expecting them to follow a path you have chosen.'),
((2,4,7,11), 'बच्चों के साथ अपनापन और सुरक्षित घर का माहौल महत्वपूर्ण दिखता है। केवल उनकी जरूरतों की व्यवस्था करने के बजाय उनके साथ समय बिताने की भी भूमिका है।', 'Affection and a secure home may matter in your dealings with children. Spending time with them is as important as arranging for their needs.'),
((6,8,10,12), 'परवरिश और मार्गदर्शन की जिम्मेदारी काम तथा घर के दूसरे दायित्वों के बीच बांटनी पड़ सकती है। हर मुश्किल खुद संभालने के बजाय सहायता लेना उपयोगी हो सकता है।', 'Caring for or guiding children may have to fit around work and other household commitments. Sharing those duties may help rather than trying to manage every difficulty alone.')],
}

# Topic-specific expressions of supportive or demanding indicators.
BALANCE = {
'personality': (('आपमें अपने निर्णय पर टिके रहने की क्षमता बन सकती है।','Sticking with your own decisions may become a strength.'),('कभी दूसरे व्यक्ति की बात मान लेने के बाद अपनी पसंद याद आ सकती है। फैसला देने से पहले थोड़ा समय मांगना उपयोगी हो सकता है।','You may sometimes realise your own preference only after agreeing to someone else’s request. Asking for a little time before deciding can help.')),
'mind': (('मन को संतुलित करने में भरोसेमंद संबंध या दिनचर्या मदद कर सकती है।','Trusted relationships or a steady routine may help you regain your balance.'),('चिंताओं को मन में रखने या किसी बात पर लंबे समय तक सोचने की प्रवृत्ति हो सकती है। भरोसेमंद व्यक्ति से बात करें।','You may keep worries to yourself or dwell on a concern for a long time. Talk to someone you trust.')),
'career': (('अनुभव बढ़ने के साथ अधिक जिम्मेदारी निभाने की क्षमता उभर सकती है।','As you gain experience, you may grow into roles with greater responsibility.'),('काम बढ़ने के साथ समय और साधन कम पड़ सकते हैं। नई जिम्मेदारी लेने से पहले देखें कि उसे निभाने की व्यवस्था भी है या नहीं।','As work increases, time or resources may become stretched. Before taking on a larger role, check that you have the means to carry it out.')),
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
'Mercury': ('बातचीत, हिसाब, बिक्री, डेटा या सॉफ्टवेयर जैसे काम में इस रुचि का उपयोग हो सकता है। काम की असली पसंद अपने कौशल और अनुभव से जांचें।','Work involving communication, accounts, sales, data or software may use these interests. Actual aptitude and experience should guide the choice.'),
'Mars': ('मशीन, तकनीकी काम, निर्माण या संचालन जैसे क्षेत्रों में समस्या सुलझाने का अवसर मिल सकता है। इनमें काम की गुणवत्ता और सुरक्षा महत्वपूर्ण रहती है।','Machinery, technical work, construction or operations offer ways to use this interest in problem-solving. Actual skills and safe working practices matter.'),
'Saturn': ('प्रशासन, उत्पादन, संचालन या गुणवत्ता जांच जैसे काम में नियमित मेहनत और जिम्मेदारी की जरूरत होती है। ऐसे काम पर विचार कर सकते हैं।','Administration, production, operations and quality control call for steady work and responsibility. These are examples worth exploring.'),
'Sun': ('प्रबंधन, प्रशासन या किसी काम की जिम्मेदारी संभालने वाली भूमिका इस संकेत से जुड़ सकती है। ऐसा पद अपनी योग्यता और अनुभव से ही मिलता है।','Management, administration or being accountable for a piece of work may fit this indication. Such positions depend on actual qualifications and experience.'),
'Jupiter': ('शिक्षण, प्रशिक्षण, सलाह या किसी विषय की विशेषज्ञता वाले काम पर विचार कर सकते हैं। दूसरों को मुश्किल बात समझा पाना इसमें उपयोगी कौशल होगा।','Teaching, training, advisory work or a specialised subject may be worth exploring. Explaining difficult things to others is a useful skill in such roles.'),
'Venus': ('डिजाइन, रचनात्मक काम, आतिथ्य या ग्राहक सेवा इस रुचि के उदाहरण हैं। इनमें ग्राहक की पसंद समझना भी एक कौशल है।','Design, creative work, hospitality or customer service are examples of this interest. Understanding what a customer wants is a skill in these fields.'),
'Moon': ('ग्राहक सेवा, समन्वय या लोगों के बदलते कार्यक्रम संभालने वाले काम पर विचार हो सकता है। इनमें सुनना और परिस्थिति के अनुसार ढलना उपयोगी रहता है।',"Customer service, coordination or work involving people's changing schedules may be worth considering. Listening and adapting to circumstances matter in these roles."),
'Rahu': ('नई तकनीक या ऐसे काम में रुचि हो सकती है जिसका तरीका अभी बदल रहा है। पहले छोटे स्तर पर कौशल और वास्तविक मांग समझना बेहतर होगा।','New technology or work in a changing field may attract your interest. Test the skill and actual demand on a small scale before committing.'),
'Ketu': ('शोध, जांच या किसी खास तकनीकी विषय की गहराई में काम करने का विचार रुचिकर हो सकता है। ऐसी विशेषज्ञता बनाने में समय और अभ्यास लगता है।','Research, investigation or deep work on a particular technical subject may interest you. Building that expertise takes time and practice.'),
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
((1,2,4,5),'मां या देखभाल करने वाले व्यक्ति के साथ अपनापन और घर की जरूरतें आपस में जुड़ सकती हैं। उनके साथ बिताया समय आपको खास मायने रख सकता है।','Affection for your mother or caregiver may be closely tied to home life. The time you spend together can be particularly meaningful.'),
((3,7,11),'मां से संबंध में नियमित बातचीत और एक-दूसरे की मदद का महत्व हो सकता है। अलग रहने पर भी संपर्क बनाए रखने की जरूरत महसूस हो सकती है।','Regular conversation and helping each other may matter in your bond with your mother. Keeping in touch may remain important even if you live apart.'),
((6,8,12),'कभी जिम्मेदारियों के चलते मां के साथ समय कम पड़ सकता है। इससे स्नेह कम होने का निष्कर्ष नहीं निकलता।','Other responsibilities may sometimes leave less time to spend with your mother. That is not evidence of a lack of affection.'),
((9,10),'मां या देखभाल करने वाले व्यक्ति की सीख और आपकी अपनी जिम्मेदारियों का आपस में संबंध दिखता है। अनुभव बढ़ने पर उनकी कही बात का नया अर्थ समझ आ सकता है।','Guidance from a mother or caregiver may connect with your own responsibilities. As you gain experience, you may come to understand earlier advice differently.')
]
MAP['father']=[
((1,2,4,5),'पिता या मार्गदर्शक से मिली सीख का असर अपने फैसलों पर हो सकता है। परिवार के अनुभव से अपने लिए रास्ता चुनने में मदद मिल सकती है।','Lessons from your father or a mentor may influence your own decisions. Family experience can help you choose a direction of your own.'),
((3,7,11),'पिता या मार्गदर्शक से संपर्क और बातचीत आपकी समझ को आकार दे सकते हैं। अलग राय होना जरूरी नहीं कि संबंध में कमी हो।','Conversation and contact with a father or mentor may shape your judgement. Having a different opinion need not mean the relationship is weak.'),
((6,8,12),'पिता या मार्गदर्शक की अपेक्षाओं और अपनी परिस्थिति के बीच कभी अंतर महसूस हो सकता है। आपकी जरूरत और उनकी सलाह दोनों को समझने का समय दें।','You may sometimes feel a difference between the expectations of a father or mentor and your own circumstances. Give yourself time to understand both.'),
((9,10),'पिता या बड़ों की सीख काम और जिम्मेदारी से जुड़ी दिखाई देती है। उनका अनुभव अपनी योग्यता विकसित करने की प्रेरणा बन सकता है।','Guidance from a father or elders is connected with work and responsibility here. Their experience may encourage you to develop your own abilities.')
]
MAP['siblings']=[
((1,3,5,9),'भाई-बहन या करीबी साथियों के साथ विचार बांटने और कुछ नया करने में रुचि हो सकती है। साथ सीखे गए अनुभव संबंध में महत्व रख सकते हैं।','You may enjoy exchanging ideas or trying something new with siblings or close peers. Experiences shared while learning can matter in those relationships.'),
((2,4,7,11),'भाई-बहनों से संबंध में अपनापन और आपसी मदद की भूमिका हो सकती है। रोज न मिल पाने पर भी जरूरत के समय साथ देने का महत्व रहेगा।','Affection and mutual help may matter in your bond with siblings. Being there for one another can matter even if you do not meet every day.'),
((6,8,10,12),'अलग व्यस्तता या जिम्मेदारी से भाई-बहनों के साथ समय और बातचीत कम हो सकती है। संपर्क की कमी को तुरंत मनमुटाव न समझें।','Different schedules and commitments may reduce time with siblings. Less frequent contact need not imply disagreement.')
]
BALANCE['mother']=(('घर की छोटी-छोटी बातों और भावनाओं को साझा करने से अपनापन बढ़ सकता है।','Sharing ordinary experiences and feelings can nurture closeness.'),('अपनी जरूरतों के बारे में सीधे बताएं; हर बात दूसरे व्यक्ति को खुद समझ आना जरूरी नहीं।','Communicate your needs directly; the other person need not guess every feeling.'))
BALANCE['father']=(('अनुभव से मिलने वाली सीख को अपने फैसलों में इस्तेमाल करना उपयोगी है।','You can benefit from a parent or mentor’s experience while making your own decisions.'),('सलाह और अपने फैसले अलग होने पर सम्मान के साथ बातचीत करना बेहतर है।','If guidance and your own judgement differ, discuss it respectfully.'))
BALANCE['siblings']=(('अपने हिस्से की जिम्मेदारी निभाना और साथ के समय को महत्व देना उपयोगी है।','Doing your share and valuing time together can support this bond.'),('तुलना या गलतफहमी को बढ़ने न दें; अपनी बात साफ कहें।','Avoid allowing comparisons or misunderstandings to grow; say what you mean.'))
MAP['friends']=[
((1,3,5,9),'दोस्ती में साझा रुचि और साथ कुछ नया सीखना महत्वपूर्ण हो सकता है। ऐसे लोगों से जुड़ाव बन सकता है जिनके साथ विचार खुलकर बांट सकें।','Common interests and learning together may matter in friendship. You may enjoy the company of people with whom you can exchange ideas freely.'),
((2,4,7,11),'दोस्ती में भरोसा, अपनापन और एक-दूसरे का साथ खास मायने रख सकते हैं। जरूरत के समय मिलने वाली मदद भी संबंध की अहम बात हो सकती है।','Trust, affection and practical help may matter in friendship. Being able to count on someone when needed can be an important part of the relationship.'),
((6,8,10,12),'काम और दूसरे दायित्वों के बीच दोस्ती को समय देना कभी कठिन हो सकता है। कुछ अच्छे संबंध धीरे-धीरे बनने की संभावना रहती है।','Work and other commitments can sometimes make it difficult to give friendships time. Some close friendships may develop gradually.'),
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
((1,2,4,5),'घर के संस्कार, अपनापन और अपने फैसले तीनों आपके लिए महत्वपूर्ण हो सकते हैं। परंपरा निभाते हुए अपनी पसंद के लिए जगह चाह सकते हैं।','Family traditions, belonging and personal choice may all matter to you. You may want room for your own preferences while respecting the customs of home.'),
((3,7,11),'परिवार के संस्कार बातचीत, आपसी मदद और रिश्तों में किए गए फैसलों से प्रकट हो सकते हैं। अलग पीढ़ियों के विचारों को साथ लेकर चलने की जरूरत हो सकती है।','Family values can show up in conversations, mutual help and decisions made together. You may need to make room for the views of different generations.'),
((6,8,12),'परिवार की कठिन जरूरतों में परंपरा और जिम्मेदारी का मतलब ज्यादा स्पष्ट हो सकता है। व्यवहारिक काम कभी भावनात्मक जुड़ाव का समय कम कर सकते हैं।','Family duties and traditions may become more apparent when difficulties arise. Practical responsibilities can sometimes leave less time for emotional connection.'),
((9,10),'बड़ों की सीख और अपनी जिम्मेदारी के बीच संबंध दिखता है। अपने लक्ष्य चुनते समय परिवार के संस्कार या प्रतिष्ठा का सवाल भी मन में आ सकता है।','Guidance from elders may connect with the responsibilities you take on. Family values or reputation can enter into the choices you make for your future.')
]
MAP['spouse']=[
((1,5,7),'जीवनसाथी में खुलकर बात करने, अपनी पसंद का सम्मान करने और साथ समय बिताने जैसी बातें आपके लिए अहम हो सकती हैं। संबंध में बराबरी भी जरूरी महसूस हो सकती है।','You may value a partner who speaks openly, respects your choices and enjoys time together. A sense of equality in the relationship can be important to you.'),
((2,4,11),'जीवनसाथी के साथ घर, बचत और परिवार की योजनाओं पर सहमति की जरूरत दिखती है। आकर्षण के अलावा रोज के जीवन का तालमेल भी आपके लिए मायने रख सकता है।','You may value agreement with a partner about home life, savings and family plans. Alongside attraction, how you get on in everyday life may matter to you.'),
((3,9,10),'जीवनसाथी के साथ बातचीत, नई बातें सीखने और अपने काम की दिशा पर आपसी सम्मान मायने रख सकता है। दोनों के अपने विचार होने की गुंजाइश चाह सकते हैं।',"Conversation, learning and respect for each other's work may matter in a partner. You may want room for both people to have their own views."),
((6,8,12),'जीवनसाथी के साथ मुश्किल विषय पर भी भरोसे से बात कर पाने की जरूरत महसूस हो सकती है। जिम्मेदारी बढ़ने पर अपनी अपेक्षा स्पष्ट कहना खास मायने रख सकता है।','You may value a partner with whom you can discuss difficult matters openly. When responsibilities increase, being able to explain what you need may matter particularly.')
]
MAP['marriage']=[
((1,5,7),'वैवाहिक जीवन में साथ और अपनी पसंद दोनों अहम हैं। घर के साझा फैसलों के साथ निजी समय और निर्णय की जगह भी जरूरी महसूस हो सकती है।','Marriage may bring together a need for companionship and personal choice. Alongside joint decisions, room for your own time and judgement can matter.'),
((2,4,11),'घर, परिवार और साझा खर्च वैवाहिक जीवन में प्रमुख बात बन सकते हैं। जिम्मेदारियों को आपस में समझ लेने से रोजमर्रा का तालमेल आसान हो सकता है।','Home life, family and shared expenses may be central to married life. Understanding who handles which responsibilities can make ordinary days easier.'),
((3,9,10),'विवाह और जीवन की दिशा का संबंध दिखता है। काम, पढ़ाई या रहने की जगह जैसे बड़े फैसलों में एक-दूसरे की राय समझना अहम हो सकता है।',"Marriage and the direction of life are connected here. Understanding each other's views on work, study or where to live may matter when making big decisions."),
((6,8,12),'वैवाहिक जीवन में रोज के दायित्व या कुछ अनकही बातें दूरी ला सकती हैं। मतभेद छोटे हों तब भी उन्हें टालते रहने से परेशानी बढ़ सकती है।','Everyday duties or matters left unsaid may sometimes lead to distance in marriage. Even small disagreements can become harder if they are continually put off.')
]
MAP['child_nature']=[
((1,3,5,9),'युवा लोगों के साथ सवाल पूछना और साथ सीखना आपके संबंध का खास हिस्सा हो सकता है। अपनी पसंद बताने के साथ उनकी रुचि सुनने का भी महत्व है।','Asking questions and learning together may be an important part of your bond with younger people. Listening to what interests them matters alongside sharing your own preferences.'),
((2,4,7,11),'बच्चों या युवाओं के साथ अपनापन, नियमित साथ और सुरक्षित घर का अनुभव महत्वपूर्ण हो सकता है। उनकी बात सुनने और उनके साथ समय बिताने की जगह रखें।','Affection, dependable company and home life may matter in your bond with younger people. Making time to listen to them is part of that relationship.'),
((6,8,10,12),'बच्चों और युवाओं के साथ आपका संबंध उनकी मुश्किलों को समझने और मदद करने से जुड़ सकता है। हर जवाब खुद देने के बजाय उनकी उम्र के अनुसार सहयोग दें।','Your connection with younger people may involve understanding their difficulties and helping them. Offering support appropriate to their age can matter more than giving every answer yourself.')
]
MAP['child_self']=[
((1,3,5),'बच्चा खुद कुछ आजमाने, सवाल पूछने और खेल में नई बात सीखने की ओर रुचि दिखा सकता है। छोटे चुनाव करने दें और उसकी वास्तविक पसंद देखें।','The child may enjoy trying things, asking questions and discovering something in play. Offer small choices and notice what the child actually likes.'),
((2,4,7,11),'घर में अपनापन और परिचित दिनचर्या बच्चे को सहज महसूस करने में मदद कर सकती है। नई जगह या लोगों से मिलने में उसे अपना समय लेने दें।','Familiar people and routines may help the child feel comfortable. Let the child take their own time when meeting new people or entering a new setting.'),
((6,8,12),'बच्चा नए अनुभव को समझने में थोड़ा समय ले सकता है। यदि कोई काम कठिन लगे, तो उसकी प्रतिक्रिया समझें और भरोसे का साथ दें।','The child may take time to make sense of an unfamiliar experience. If a task seems difficult, notice their response and offer reassurance.'),
((9,10),'कहानी, खेल और उम्र के अनुसार छोटे काम बच्चे की जिज्ञासा जगाने के तरीके हो सकते हैं। उसकी अपनी गति और रुचि का सम्मान करें।',"Stories, play and small age-appropriate tasks may encourage curiosity. Respect the child's own pace and interests.")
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
 ((1,4,5),'घर की सुविधा के साथ वहां अपनापन महसूस होना भी महत्वपूर्ण है। कोई फैसला व्यावहारिक रूप से ठीक हो तब भी परिवार की प्रतिक्रिया मन पर असर डाल सकती है।',"Feeling understood at home may matter alongside its practical comforts. Even when a decision is convenient, the family's reaction can affect how you feel about it."),
 ((2,7,11),'करीबी लोगों के साथ उम्मीद और साझा योजनाएं मन पर असर डाल सकती हैं। किसी की जरूरत अपनी जरूरत से अलग हो तो छोटी बात भी मन पर लग सकती है।','Expectations and plans shared with close people may affect your feelings. When their needs differ from yours, a small matter can become personally important.'),
 ((3,6,10),'काम और संपर्क की व्यस्तता में परिवार के लिए समय कम हो सकता है। परिवार से प्यार होना और हर समय उसके लिए उपलब्ध होना अलग बातें हैं।','Work and a busy schedule can leave less time for family. Loving family members and being available at all times are different things.'),
 ((8,9,12),'परिवार की कुछ बातें मन में रह सकती हैं। घर की जरूरतें पूरी होने के बावजूद अलग विचार या अनकही चिंता रह सकती है।','Some family matters may stay on your mind without being discussed. Different views or unspoken concerns can exist even when household needs are met.')
 ]),
 'family_culture':('Jupiter',[
 ((1,4,5,9),'सीख, पारिवारिक मूल्यों और जीवन को समझने का तरीका आपस में जुड़ सकते हैं। आप परंपराओं को केवल निभाने की बजाय उनका अर्थ समझना चाह सकते हैं।','Learning, family values and your way of making sense of life are closely connected. Tradition may be meaningful to you when you understand its purpose rather than merely observing it. You may want inherited principles to fit your own judgement as you take on greater responsibility.'),
 ((2,7,11),'पारिवारिक मूल्यों की अभिव्यक्ति साझा फैसला लेने, संबंध निभाने और घर की जरूरत के साथ हो सकती है। अलग पीढ़ियों के विचारों का सामना होने पर आपको मूल्य और व्यवहार के बीच का अंतर समझना पड़ सकता है।','Family values may become most visible in decisions about relationships, resources and how people support each other. Different generations can share principles while disagreeing about how to put them into practice. The native’s experience may involve finding a workable place between those approaches.'),
 ((3,6,8,10,12),'परिवार की सीख का वास्तविक महत्व अलग परिस्थिति, जिम्मेदारी या मुश्किल अनुभव में समझ आ सकता है। सभी मान्यताओं को बिना सवाल स्वीकार करने के बजाय उनकी व्यावहारिक उपयोगिता से अपनी समझ बना सकते हैं।','The practical meaning of family teachings may become clearer through responsibilities and unfamiliar or difficult experiences. Rather than accepting every inherited view without question, you may gradually form a judgement about which principles remain useful in the circumstances in which you live.')
 ]),
 'money':('Jupiter',[
 ((1,5,9),'ज्ञान और अनुभव से कमाई की क्षमता बढ़ाने पर जोर दिखाई देता है। अच्छा अवसर पहचान लेना और उससे असल लाभ मिलना अलग बातें हैं।','The emphasis is on increasing earning capacity through knowledge and experience. Recognising an opportunity and actually profiting from it are different things.'),
 ((2,4,11),'पैसा बढ़ने के साथ घर और परिवार के लिए सुरक्षित आधार बनाने की इच्छा भी हो सकती है। पैसा मिलना और उसे लंबे समय तक संभालना अलग बातें हैं।','Along with higher earnings, you may want a secure base for yourself and your family. Receiving money and retaining it over time are different matters.'),
 ((3,6,10),'रोज के काम, संपर्क और कौशल से आमदनी का रास्ता जुड़ता है। एक बड़े लाभ की उम्मीद से ज्यादा लगातार उपयोगी काम करने का महत्व दिखाई देता है।','Earnings may be connected to work, contacts and skills. Doing useful work regularly may matter more than hoping for one exceptional gain.'),
 ((7,8,12),'साझा जिम्मेदारी और काम आगे बढ़ाने का खर्च कमाई के साथ जुड़ सकता है। अच्छी आय का अर्थ अपने आप अच्छी बचत नहीं होता।','Shared responsibilities or the cost of developing your work may grow alongside earnings. Good income does not automatically mean good savings.')
 ]),
 'education':('Mercury',[
 ((1,3,5),'किसी बात को अपने शब्दों में समझना और उस पर सवाल पूछना सीखने में मदद कर सकता है। केवल उत्तर याद रखने के बजाय स्वयं उदाहरण खोजने की रुचि हो सकती है।','Explaining a subject in your own words and asking questions may help you learn. You may enjoy finding examples rather than simply memorising answers.'),
 ((2,4,7,11),'बातचीत और किसी के समझाने से विषय जल्दी स्पष्ट हो सकता है। दूसरे को अपनी समझ बताने पर खुद की समझ भी बेहतर हो सकती है।','Discussion and a clear explanation from someone else may help a subject make sense. Explaining it back can also strengthen your own understanding.'),
 ((6,8,12),'कठिन बात की तह तक पहुंचने और जानकारी में संबंध खोजने में रुचि हो सकती है। तेज जवाब देने की तुलना में सही समझ विकसित करना महत्वपूर्ण रह सकता है।','You may enjoy getting to the bottom of a difficult idea and finding connections in information. Understanding it properly may matter more than answering quickly.'),
 ((9,10),'पढ़ाई को वास्तविक काम से जोड़ने की रुचि दिखाई देती है। कोई विषय काम में कैसे लगेगा, यह समझ आने पर पढ़ाई ज्यादा रुचिकर हो सकती है।','You may like to connect study with actual work. A subject can become more interesting once you understand how you can use it.')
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
                    'Work that involves understanding complicated information and solving problems may suit you better than repetitive work. Your career may take a few turns before you settle into a direction that makes good use of your skills.')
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
            body.append(('कठिन काम संभालने का अनुभव किसी विषय में आपकी विशेषज्ञता बढ़ा सकता है। अपनी योग्यता को केवल पद की स्थिरता से न आंकें।',
                         'Experience with demanding assignments may help develop a speciality. Do not confuse stability of position with ability.'))
            trace.append((f'{PLANET_HI[lord]} केंद्र और त्रिकोण दोनों का स्वामी है।',f'{lord} is a yogakaraka (lord of both an angle and a trine); occupation of natal house {loc} alone does not imply weak ability.'))
    if key=='money' and loc==11:
        gl=F.lord(11)
        gloc=F.h_of(gl)
        if F.P[gl]['dig'] in ('own','exalted','moolatrikona') and gloc in (1,5,9,11):
            conclusion=('इस कुंडली में धन का मुख्य विषय कमाई के रास्ते और उन्हें बचत में बदलना है। काम में पहचान, अनुभव और संपर्क बढ़ाने से आय के अवसरों का विस्तार होने की पारंपरिक संभावना दिखती है।',
                        'Your prospects for earning may improve as you gain experience, build your reputation and make useful professional contacts. Earning and keeping money are two different things for you.')
            body=[('आय बढ़े तो महीने के अंत में बची हुई रकम को अलग से देखें। बार-बार होने वाले खर्च और एक बार के खर्च में फर्क करना उपयोगी रहेगा।',
                   'If income rises, look separately at the money left at the end of the month. Separate expenses that recur from one-off purchases.')]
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
 'family_culture':(('घर की परंपराओं और परिवार से अपेक्षाओं की बात सामने आ सकती है।','Family traditions and what relatives expect may become subjects of conversation.'),('परंपरा निभाने और अपनी परिस्थिति में सही फैसला करने के बीच फर्क समझना पड़ सकता है।','You may need to distinguish respecting a tradition from making a decision that fits your present circumstances.')),
 'spouse':(('साथी या साझेदारी से जुड़ी अपनी जरूरतों को समझने का विषय सक्रिय हो सकता है।','Understanding what you need from a partnership may come into focus.'),('अपेक्षाओं में फर्क हो तो स्पष्ट बात करने का समय रखें।','Set aside time to discuss differing expectations.')),
 'marriage':(('विवाह या साझेदारी के बारे में अपनी वर्तमान स्थिति और साझा योजनाओं पर विचार करें।','Reflect on your current relationship circumstances and any shared plans.'),('व्यावहारिक जिम्मेदारियों और मतभेदों पर समय लेकर बात करें।','Take time to discuss practical responsibilities and disagreements.')),
 'child_self':(('बच्चे के अनुभव और रुचि पर ध्यान दें।','Pay attention to the child’s experiences and interests.'),('उम्र के अनुसार सहायता दें।','Offer age-appropriate support.')),
 'child_nature':(('युवाओं को सीखने और अपनी रुचि समझने में सहयोग दें।','Support younger people in learning and discovering their interests.'),('उनकी तुलना दूसरों से करने के बजाय जरूरत के अनुसार सहयोग करें।','Offer support according to their needs rather than comparing them with others.')),

 'mother':(('मां या देखभाल करने वाले व्यक्ति के साथ बातचीत और समय देने की जरूरत महसूस हो सकती है।','You may want to make more time to speak with your mother or caregiver.'),('घर की दूसरी जिम्मेदारियां समय मांगें तो भी मां से संपर्क बनाए रखने का समय निकालें।','If other household duties demand time, it may help to stay in touch with your mother or caregiver.')),
 'father':(('पिता या बड़ों की सलाह अपने फैसले में उपयोगी लग सकती है।','Advice from your father or elders may be worth considering as you make your own decisions.'),('राय अलग होने पर बिना जल्द निष्कर्ष निकाले बात सुनना उपयोगी हो सकता है।','When opinions differ, listening before reaching a conclusion may be useful.')),
 'siblings':(('भाई-बहन या करीबी साथियों से संपर्क और मदद की बात सामने आ सकती है।','There may be reason to reconnect with siblings or close peers or to help one another.'),('अलग कार्यक्रम के कारण बात करने का समय न मिलने पर जानबूझकर थोड़ा समय निकालें।','If competing schedules leave little time to talk, deliberately make a little time for each other.')),

 'friends':(('साझा रुचि वाले लोगों के साथ मिलना-जुलना अच्छा लग सकता है।','Meeting people who share your interests may be enjoyable in this period.'),('दोस्ती में अलग राय होने पर उसे संबंध खराब होने का संकेत न समझें।','Different views among friends need not be a sign that a friendship is failing.')),
 'career':(('इस समय काम में नई जिम्मेदारी या नया कौशल सीखने की बात सामने आ सकती है। काम का तरीका और अपेक्षाएं समझकर आगे बढ़ें।','During this period, new duties or a skill to learn may become a focus. Establish what the work requires before taking on more.'),('इस समय काम का दबाव या बदलाव संभालना पड़ सकता है। जल्दबाजी में नौकरी या काम छोड़ने के बजाय अपनी स्थिति साफ समझें।','Changes or pressure at work may be worth watching during this period. Understand your actual position before making a sudden decision about leaving a role.')),
 'money':(('कमाई और बचत की स्थिति दोबारा देखने का समय हो सकता है। आमदनी के साथ बची रकम पर भी नजर रखें।','This period may bring income and saving into focus. Look at what remains after expenses as well as total income.'),('खर्च या साझा देनदारी के कारण बचत पर असर पड़ सकता है। बड़े खर्च से पहले एक बार का और नियमित खर्च अलग समझें।','Expenses or shared commitments may put pressure on savings. Before a large expense, distinguish what you pay once from what will recur.')),
 'relationships':(('बातचीत और साझा योजनाओं के जरिए संबंध को मजबूत करने पर ध्यान दें।','Focus on strengthening relationships through communication and shared plans.'),('अलग अपेक्षाओं या तनाव को बातचीत से स्पष्ट करने का समय हो सकता है।','This may be a time to discuss differing expectations or tension.')),
 'family':(('घर में साथ और जिम्मेदारियों की व्यवस्था पर ध्यान जा सकता है। सामान्य व्यस्तता में भी परिवार के लिए समय निकालना महत्वपूर्ण हो सकता है।','Time together and the way duties are arranged at home may matter more in this period. Ordinary busy days can also be a chance to make time for family.'),('घर की जरूरतों के कारण अतिरिक्त समय देना पड़ सकता है। जिम्मेदारी का बंटवारा पहले समझना उपयोगी रहेगा।','Extra household needs may require time. It can help to agree on who is responsible for what before pressure builds.')),
 'education':(('अभ्यास करने या नया विषय सीखने का मन हो सकता है। सीखने का नियमित समय तय करना उपयोगी रहेगा।','You may feel more drawn to practice or a new subject. Setting aside a regular time for learning may be useful.'),('कठिन विषय में एक से अधिक कोशिश की जरूरत हो सकती है। जल्दी नतीजे के बजाय छोटे हिस्सों में अभ्यास करें।','A difficult subject may take more than one attempt. Practise in smaller parts instead of expecting immediate results.')),
 'property':(('रहने की व्यवस्था और घर की जरूरतों पर फिर से विचार करने का समय हो सकता है।','You may revisit where and how you live during this period.'),('घर के रखरखाव या साझा खर्च पर बात करना जरूरी हो सकता है। बड़े बदलाव का फैसला वास्तविक जरूरत और उपलब्ध साधन देखकर करें।','Home maintenance or shared costs may deserve attention. Base a major change on actual needs and available resources.')),
 'travel':(('नई जगह जाने या अलग वातावरण में काम सीखने के बारे में विचार हो सकता है।','Thoughts of visiting somewhere new or learning to work in a different setting may arise.'),('यात्रा या रहने की योजना में बदलाव की गुंजाइश रखें। वास्तविक कार्यक्रम और जिम्मेदारियां देखकर फैसला करें।','Allow room for a change of travel or living plans. Check actual schedules and commitments before deciding.')),
 'conflicts':(('किसी उलझे विषय में बातचीत और वास्तविक जानकारी से हल निकालने का अवसर हो सकता है।','A complicated matter may call for conversation and reliable information rather than an immediate answer.'),('मतभेद में जल्द जवाब देने से बात बढ़ सकती है। निष्पक्ष सलाह लेकर पूरी परिस्थिति समझना उपयोगी है।','A quick reply in a disagreement may make things harder. Impartial advice and a fuller account can help.')),
 'mind':(('मन के लिए अपने समय और करीबी लोगों के साथ को महत्व देने का समय हो सकता है।','This may be a period to make time for yourself and the people close to you.'),('व्यस्तता या जिम्मेदारी के बीच आराम कम पड़ सकता है। मन की बात दबाकर रखने के बजाय भरोसेमंद व्यक्ति से कहें।','Rest may be squeezed by responsibilities. If something is weighing on your mind, consider talking it through with someone you trust.')),
 'personality':(('अपनी प्राथमिकताएं तय करने और कुछ काम अपने तरीके से करने की इच्छा बढ़ सकती है।','You may feel a greater need to decide your own priorities or do a task your own way.'),('दूसरों की उम्मीद और अपनी जरूरत में अंतर महसूस हो सकता है। फैसला करने से पहले अपनी स्थिति समझें।','You may notice a difference between what other people expect and what you need. Take stock before deciding.')),
 'spirituality':(('पढ़ने, सेवा करने या किसी अनुभव का अर्थ समझने के लिए समय देना रुचिकर हो सकता है।','You may be drawn to reading, service or thinking about the meaning of an experience.'),('कुछ सवालों के जवाब अभी न मिलें तो उन्हें धीरे-धीरे समझने का समय दें।','If some questions remain unanswered, allow time to understand them gradually.')),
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

def period_age_pair(birth, start, end):
    """Completed ages at the displayed period boundaries, not event forecasts."""
    def day(value):
        return value.date() if isinstance(value, dt.datetime) else value
    birth, start, end = map(day, (birth, start, end))
    def age(at):
        return at.year - birth.year - ((at.month, at.day) < (birth.month, birth.day))
    a, b = age(start), age(end)
    if a < 0 or b < a:
        return ('', '')
    return (f'आयु {a} वर्ष', f'Age {a}') if a == b else (f'आयु {a}–{b} वर्ष', f'Ages {a}–{b}')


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
