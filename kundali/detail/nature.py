"""detail top-of-report paragraphs: nature, body build, abilities/strengths/weaknesses by rising sign.
Each phrase is kept only where at least two independent works agree (internal ledger lists them);
where they disagree on height the wording gives a range, and an unmatched point is left out."""
# index 0 = Aries ... 11 = Pisces; each value is (Hindi, English); None = no agreed point
NATURE = [
 ('हिम्मती, आगे बढ़कर काम शुरू करने वाले और महत्वाकांक्षी', 'courageous, enterprising and ambitious'),
 ('धीरज वाले, मेहनत में टिके रहने वाले और पक्के इरादे के; संगीत, सुंदरता और आराम की चीज़ें पसंद करने वाले', 'patient, persevering and strong-willed, with a love of music, beauty and comfort'),
 ('तेज़ दिमाग वाले, पढ़ने-लिखने और बातचीत में अच्छे, और बदलाव पसंद करने वाले', 'quick-minded, good at reading, writing and conversation, and fond of change'),
 ('भावुक, संवेदनशील, परिवार और घर से गहरा लगाव रखने वाले, और हालात के साथ ढल जाने वाले', 'emotional and sensitive, deeply attached to home and family, and able to adapt'),
 ('महत्वाकांक्षी, बड़े दिल वाले और रिश्तों में सच्चे', 'ambitious, warm-hearted and sincere in relationships'),
 ('सोच-समझकर और तरीके से काम करने वाले, व्यावहारिक और पैसे के मामले में सावधान', 'methodical, practical, discerning and careful with money'),
 ('न्याय, शांति और मेल-जोल पसंद करने वाले, और लोगों व बातों को अच्छी तरह परखने वाले', 'fond of fairness, peace and harmony, and good at weighing people and matters'),
 ('पक्के इरादे वाले, तेज़ समझ वाले, और गहरी व छिपी बातों में रुचि रखने वाले', 'determined and sharp-minded, with an interest in deep and hidden subjects'),
 ('ईमानदार, उसूलों पर चलने वाले, आस्था रखने वाले और ऊर्जा से भरे', 'honest, principled, full of faith and energy'),
 ('मेहनती, लगन वाले और अपने लक्ष्य पर टिके रहने वाले', 'hard-working, persevering and steady in purpose'),
 ('समझदार, दूसरों की मदद करने वाले, इंसानियत रखने वाले और थोड़े संकोची', 'intelligent, humane and helpful, and somewhat reserved'),
 ('धार्मिक या दार्शनिक सोच वाले, ईमानदार और दूसरों का भला चाहने वाले', 'religious or philosophical in outlook, honest and kind to others'),
]
BODY = [
 ('मध्यम कद', 'medium height'),
 ('छोटा से मध्यम कद और मज़बूत, ठोस बनावट', 'short-to-medium height and a sturdy, solid build'),
 ('लंबा कद और सीधी, तनी हुई बनावट', 'tall, with an upright, straight build'),
 ('छोटा से मध्यम कद, ऊपरी शरीर (छाती-कंधे) चौड़ा', 'short-to-medium height, with a broader upper body (chest and shoulders)'),
 ('मध्यम कद, चौड़े कंधे और गठी हुई बनावट', 'medium height, broad shoulders and a well-built frame'),
 ('मध्यम से लंबा कद', 'medium-to-tall height'),
 ('मध्यम से लंबा कद और सुडौल, संतुलित बनावट', 'medium-to-tall height and a well-proportioned build'),
 ('औसत से ऊँचा कद और मज़बूत हड्डियों वाली, गठी बनावट', 'above-average height and a well-built, strong-boned frame'),
 ('भरी हुई, अच्छी तरह विकसित बनावट', 'a full, well-developed build'),
 ('लंबा कद और पतली, छरहरी बनावट', 'tall, with a slim build'),
 ('लंबा कद', 'tall'),
 ('छोटा से मध्यम कद और भरी हुई, ठोस बनावट', 'short-to-medium height and a solid, well-filled build'),
]
STRENGTH = [
 ('योजना बनाकर काम आगे बढ़ाना', 'planning and driving work forward'),
 ('लंबे समय तक धीरज से मेहनत करना और सोची हुई बात को पूरा करना', 'steady, patient effort and carrying ideas through'),
 ('लिखना, पढ़ना, बोलना और नई चीज़ें जल्दी समझना', 'writing, reading, speaking and picking up new things quickly'),
 ('परिवार की देखभाल और लोगों के मन को समझना', 'caring for family and understanding how people feel'),
 ('दरियादिली और वफ़ादारी', 'generosity and loyalty'),
 ('बारीकी से जाँचना, हिसाब-किताब और व्यावहारिक समझ', 'careful checking, keeping accounts and practical sense'),
 ('सही-गलत को तौलना और दूर की सोचना', 'weighing right and wrong and thinking ahead'),
 ('मुश्किलों के आगे न झुकना और गहराई से खोज करना', 'not giving way before obstacles and looking deeply into things'),
 ('पढ़ाई, ज्ञान और ऊँची सोच', 'study, knowledge and higher thinking'),
 ('लगातार मेहनत और रुकावटों से पार पाना', 'sustained hard work and overcoming obstacles'),
 ('गहरी सोच और लोगों को समझना', 'deep thinking and understanding people'),
 ('सच्चाई पर चलना और दूसरों के काम आना', 'truthfulness and being of use to others'),
]
WEAK = [
 ('जल्दी गुस्सा और जल्दबाज़ी', 'a quick temper and haste'),
 ('ज़िद, और बात न सुनी जाए तो गुस्सा', 'stubbornness, and anger when not listened to'),
 ('मन का डगमगाना और फ़ैसला लेने में देर', 'a wavering mind and delay in decisions'),
 ('ज़रूरत से ज़्यादा संवेदनशीलता और बदलता मूड', 'over-sensitivity and changing moods'),
 None,
 ('अपने आप पर भरोसे की कमी', 'a lack of self-confidence'),
 None,
 ('बोलने में तीखापन', 'sharpness of speech'),
 None,
 None,
 None,
 ('मन की बेचैनी और टिककर न रहना', 'restlessness and difficulty staying settled'),
]
# planets in the first part that change the build (two works agree): Jupiter = large, dignified frame; Saturn = tall, lean
BODY_PLANET = {'Jupiter': ('पहले हिस्से में गुरु होने से शरीर बड़ा और रौबदार हो सकता है', 'with Jupiter in the first part, the frame can be larger and dignified'),
               'Saturn': ('पहले हिस्से में शनि होने से कद लंबा और बनावट छरहरी हो सकती है', 'with Saturn in the first part, the build can be taller and slimmer')}
