"""Reader-facing diary labels, in (Hindi, English) pairs.

No independent astrological verdicts live in this module. Interpretations and
timing are supplied by the shared plain-reading engine.
"""

TOPICS = {
    "personality": ("आपका स्वभाव और जीवन की दिशा", "Your nature and direction in life"),
    "mind": ("मन, भावनाएँ और तनाव", "Your mind, feelings and stress"),
    "family": ("परिवार और घर के रिश्ते", "Family relationships"),
    "family_culture": ("परिवार के संस्कार और परंपराएँ", "Family values, upbringing and traditions"),
    "mother": ("माँ के साथ रिश्ता", "Your relationship with your mother"),
    "father": ("पिता के साथ रिश्ता", "Your relationship with your father"),
    "siblings": ("भाई-बहन के साथ रिश्ता", "Your relationship with siblings"),
    "friends": ("दोस्ती और लोगों का साथ", "Friends and your social circle"),
    "relationships": ("करीबी रिश्तों में आपका स्वभाव", "How you approach close relationships"),
    "marriage": ("विवाह और वैवाहिक जीवन", "Marriage and married life"),
    "spouse": ("जीवनसाथी और आपसी समझ", "Spouse and mutual understanding"),
    "children": ("बच्चों की परवरिश और देखभाल", "Parenting and caring responsibilities"),
    "child_nature": ("बच्चों के साथ आपका रिश्ता", "Your bond with children"),
    "education": ("पढ़ाई, कौशल और नई बातें सीखना", "Education, skills and learning"),
    "career": ("काम, नौकरी या अपना व्यवसाय", "Work, employment or your own business"),
    "money": ("कमाई, खर्च और बचत", "Income, spending and savings"),
    "property": ("घर और रहने की व्यवस्था", "Home and living arrangements"),
    "travel": ("यात्रा और नई जगह बसना", "Travel and living somewhere new"),
    "conflicts": ("मतभेद और कठिन परिस्थितियाँ", "Disagreements and difficult situations"),
    "health": ("रोज़मर्रा की देखभाल", "Everyday wellbeing"),
    "spirituality": ("आस्था और जीवन का अर्थ", "Faith and meaning in life"),
}
ADULT_ORDER = tuple(TOPICS)
CHILD_ORDER = ("personality", "child_nature", "mind", "family", "family_culture", "mother", "father", "siblings", "friends", "education")
CHILD_TITLES = {
    "personality": ("बच्चे को समझना", "Getting to know your child"),
    "child_nature": ("बच्चे का स्वभाव और रुचियाँ", "Temperament and interests"),
    "mind": ("भावनाओं को समझना", "Understanding feelings"),
    "family": ("परिवार का प्यार और साथ", "Love and support at home"),
    "family_culture": ("परिवार की अच्छी आदतें और संस्कार", "Home routines and family values"),
    "mother": ("माँ का साथ", "Support from the mother"),
    "father": ("पिता का साथ", "Support from the father"),
    "siblings": ("भाई-बहन और साथ खेलना", "Siblings and playing together"),
    "friends": ("दोस्ती और साथ बढ़ना", "Friendships and growing together"),
    "education": ("खेल और सीखने के अवसर", "Play and opportunities to learn"),
}
MARRIAGE_TITLES = {
    "unmarried": ("विवाह और जीवनसाथी चुनने की समझ", "Marriage and choosing a partner"),
    "married": ("वैवाहिक जीवन और साझा जिम्मेदारियाँ", "Married life and shared responsibilities"),
    "separated": ("वैवाहिक अनुभव और आगे की दिशा", "Marital experience and the way forward"),
    "divorced": ("वैवाहिक अनुभव और आगे की दिशा", "Marital experience and the way forward"),
    "widowed": ("वैवाहिक अनुभव और आगे का जीवन", "Marriage experience and life ahead"),
}
SPOUSE_TITLES = {
    "unmarried": ("जीवनसाथी में अपेक्षित गुण", "Qualities you may value in a partner"),
    "married": ("जीवनसाथी के साथ आपसी समझ", "Understanding between you and your spouse"),
    "separated": ("रिश्तों में समझ और सीमाएँ", "Understanding and boundaries in relationships"),
    "divorced": ("रिश्तों में समझ और सीमाएँ", "Understanding and boundaries in relationships"),
    "widowed": ("जीवनसाथी से जुड़ी भावनाएँ और आपका अनुभव", "Your experience of partnership and its meaning"),
}

def title(key, child=False, marital_status="unspecified"):
    if child:
        return CHILD_TITLES.get(key, TOPICS[key])
    if key == "marriage":
        return MARRIAGE_TITLES.get(marital_status, TOPICS[key])
    if key == "spouse":
        return SPOUSE_TITLES.get(marital_status, TOPICS[key])
    return TOPICS[key]
