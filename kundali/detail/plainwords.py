"""Rewrite classic interpretation text (same verified classic logic) into plain everyday words for plain.
Only vocabulary is changed (term -> plain term, formal Hindi -> everyday Hindi); meaning is kept.
Sentences that still carry jargon after rewriting are dropped by the plain plain filter."""
import re
ORD_T = ['प्रथम','द्वितीय','तृतीय','चतुर्थ','पंचम','षष्ठ','सप्तम','अष्टम','नवम','दशम','एकादश','द्वादश']
ORD_N = ['पहला','दूसरा','तीसरा','चौथा','पाँचवाँ','छठा','सातवाँ','आठवाँ','नौवाँ','दसवाँ','ग्यारहवाँ','बारहवाँ']
ORD_O = ['पहले','दूसरे','तीसरे','चौथे','पाँचवें','छठे','सातवें','आठवें','नौवें','दसवें','ग्यारहवें','बारहवें']
LORDN = ['लग्नेश','धनेश','तृतीयेश','चतुर्थेश','पंचमेश','षष्ठेश','सप्तमेश','अष्टमेश','नवमेश','दशमेश','एकादशेश','द्वादशेश']
POST = r'(?:में|का|की|के|से|पर|को|तक|वाले|वाली|वाला)'
_D = '\u0900-\u097F'
def _w(x): return rf'(?<![{_D}]){x}(?![{_D}])'

def _hi_house(s):
    # lords first: "दशमेश" -> "दसवें हिस्से का मालिक"
    for i, n in enumerate(LORDN):
        s = re.sub(_w(n), 'कुंडली का मुख्य ग्रह' if i == 0 else f'{ORD_O[i]} हिस्से का मालिक', s)
    # "दशम भाव" -> oblique form if a postposition follows within the clause, else direct form
    def rep(m):
        i = ORD_T.index(m.group(1)); rest = m.string[m.end():m.end() + 60]
        clause = re.split(r'[।:;,.]', rest, 1)[0]
        obl = re.match(rf'\s*(\([^)]*\)\s*)?{POST}(?![{_D}])', rest) or re.search(rf'(?<![{_D}]){POST}(?![{_D}])', ' '.join(clause.split()[:4]))
        return (ORD_O[i] + ' हिस्से') if obl else (ORD_N[i] + ' हिस्सा')
    s = re.sub(rf'(?<![{_D}])({"|".join(ORD_T)}) भाव(?!ों|[{_D}])', rep, s)
    s = re.sub(rf'(?<![{_D}])({"|".join(ORD_T)}) भावों', lambda m: ORD_O[ORD_T.index(m.group(1))] + ' हिस्सों', s)
    s = re.sub(rf'(?<![{_D}])({"|".join(ORD_T)})(?=(?:,| एवं| और| या)\s)', lambda m: ORD_O[ORD_T.index(m.group(1))], s)  # "षष्ठ, अष्टम एवं द्वादश भाव"
    s = re.sub(_w('इस भाव'), 'इस हिस्से', s); s = re.sub(_w('अपने ही भाव'), 'अपने ही हिस्से', s); s = re.sub(_w('उस भाव'), 'उस हिस्से', s)
    s = re.sub(_w('भावों'), 'हिस्सों', s); s = re.sub(r'भाव-फल', 'हिस्से का फल', s)
    s = re.sub(rf'(?<![{_D}])से ({"|".join(ORD_T)})', lambda m: 'से ' + ORD_O[ORD_T.index(m.group(1))], s)
    return s

HI_WORDS = [
    ('जन्म नक्षत्र', 'जन्म-तारा'), ('नक्षत्र', 'तारा'), ('महादशा', 'बड़ा समय\u2063'), ('अंतर्दशा', 'छोटा समय\u2063'), ('प्रत्यंतर दशा', 'बहुत छोटा समय\u2063'),
    ('दशा', 'समय\u2063'), ('लग्न', 'उगती राशि'), ('मूलत्रिकोण', 'अपनी पसंदीदा राशि'), ('स्वराशि', 'अपनी राशि'), ('उच्च राशि', 'सबसे मज़बूत राशि'),
    ('नीच राशि', 'सबसे कमज़ोर राशि'), ('उच्च', 'सबसे मज़बूत हालत'), ('नीच', 'सबसे कमज़ोर हालत'), ('अतिमित्र', 'बहुत दोस्ताना'), ('अतिशत्रु', 'बहुत असहज'),
    ('योगकारक', 'ख़ास तौर पर शुभ'), ('कारक ग्रहों', 'सूचक ग्रहों'), ('कारक', 'सूचक'), ('दृष्टि', 'नज़र'), ('गोचर', 'ग्रहों की चाल'), ('वक्री', 'उल्टी चाल वाला'),
    ('अस्त', 'सूर्य के बहुत पास'), ('पाप ग्रह', 'सख़्त ग्रह'), ('पापी ग्रह', 'सख़्त ग्रह'), ('क्रूर ग्रह', 'सख़्त ग्रह'), ('केंद्र', 'मुख्य हिस्सों (पहला, चौथा, सातवाँ, दसवाँ)'),
    ('त्रिकोण', 'भाग्य वाले हिस्सों (पहला, पाँचवाँ, नौवाँ)'), ('दुःस्थान', 'कठिन हिस्से'), ('जातक', 'व्यक्ति'), ('एवं', 'और'), ('अतः', 'इसलिए'), ('स्थित हैं', 'बैठे हैं'),
    ('स्थित है', 'बैठा है'), ('स्वामी', 'मालिक'), ('हेतु', 'के लिए'), ('उत्तम', 'बहुत अच्छा'), ('शुभ फल', 'अच्छे फल'), ('लाभकारी', 'फ़ायदेमंद'), ('आरंभ', 'शुरुआत'),
    ('मुहूर्त', 'शुभ समय'), ('प्रबल', 'मज़बूत'), ('बलवान', 'मज़बूत'), ('संकेत', 'इशारा'), ('विशेष', 'ख़ास'), ('किंतु', 'लेकिन'), ('परंतु', 'लेकिन'), ('यदि', 'अगर'),
]
EN_WORDS = [
    (r'\bPancha Mahapurusha\b', 'great-person'), (r'\blagna lord\b', 'chart’s main planet'), (r'\bascendant lord\b', 'chart’s main planet'),
    (r'\bascendant\b', 'rising sign'), (r'\blagna\b', 'rising sign'), (r'\bmahadashas\b', 'main periods'), (r'\bmahadasha\b', 'main period'),
    (r'\bantardashas\b', 'sub-periods'), (r'\bantardasha\b', 'sub-period'), (r'\bpratyantar(?:dasha)?\b', 'short period'), (r'\bdashas\b', 'periods'), (r'\bdasha\b', 'period'),
    (r'\bnakshatra\b', 'birth star'), (r'\bmoolatrikona\b', 'its favourite sign'), (r'\bexalted\b', 'in its strongest sign'), (r'\bexaltation\b', 'strongest sign'),
    (r'\bdebilitated\b', 'in its weakest sign'), (r'\bdebilitation\b', 'weakest sign'), (r'\byogakaraka\b', 'especially lucky planet'),
    (r'\bfunctional benefics?\b', 'helpful planet'), (r'\bfunctional malefics?\b', 'planet that needs care'), (r'\bbenefics\b', 'gentle planets'), (r'\bbenefic\b', 'gentle'),
    (r'\bmalefics\b', 'harsh planets'), (r'\bmalefic\b', 'harsh'), (r'\bretrograde\b', 'moving backwards'), (r'\bcombust\b', 'too close to the Sun'),
    (r'\btransiting\b', 'moving'), (r'\btransits\b', 'planet movements'), (r'\btransit\b', 'movement'), (r'\bsignificators?\b', 'indicator'), (r'\bkarakas?\b', 'indicator'),
    (r'\bkendras?\b', 'pillar parts (1st, 4th, 7th, 10th)'), (r'\btrikonas?\b', 'fortune parts (1st, 5th, 9th)'), (r'\bdusthanas?\b', 'difficult parts'),
    (r'\bmuhurta\b', 'auspicious time'), (r'\bnatal\b', 'birth-chart'), (r"\bgreat friend's sign\b", 'very friendly sign'), (r"\bfriend's sign\b", 'friendly sign'), (r'\bgreat enemy sign\b', 'very uncomfortable sign'), (r'\benemy sign\b', 'less comfortable sign'), (r"\bgreat enemy's sign\b", 'very uncomfortable sign'), (r"\benemy's sign\b", 'less comfortable sign'), (r'\((?:great )?friend\)', '(friendly sign)'), (r'\((?:great )?enemy\)', '(less comfortable sign)'), (r'\(neutral\)', '(ordinary state)'), (r'\(own sign\)', '(its own sign)'), (r'\bBeing moving backwards\b', 'As it appears to move backwards'), (r'\bgreat friend\b', 'very friendly'), (r'\bgreat enemy\b', 'very uncomfortable'),
]
def _en_house(s):
    s = re.sub(r'\b(\d{1,2}(?:st|nd|rd|th)) lord\b', r'owner of the \1 part', s)
    s = re.sub(r'\blords\b', 'owners', s); s = re.sub(r'\blord\b', 'owner', s)
    s = re.sub(r'((?:\d{1,2}(?:st|nd|rd|th)(?:,\s*|\s+(?:and|or)\s+|/))+\d{1,2}(?:st|nd|rd|th))\s+houses?\b', r'\1 parts', s)
    s = re.sub(r'\b(\d{1,2}(?:st|nd|rd|th))\s+houses?\b', r'\1 part', s)
    s = re.sub(r'\b(this|that|its own|own|the same) house\b', r'\1 part', s); s = re.sub(r'\bhouses\b', 'parts', s)
    return s

def hi(s):
    if not s: return ''
    s = _hi_house(s)
    for a, b in HI_WORDS: s = re.sub(_w(a), b, s)
    s = re.sub(r'उगती राशि का व्यक्ति', 'उगती राशि वाला व्यक्ति', s)
    s = re.sub(r'(\S+ हिस्से) और \1 का मालिक', r'\1 और उसके मालिक', s)
    s = re.sub(r'(\S+ हिस्से) और \1 के मालिक', r'\1 और उसके मालिक', s)
    s = re.sub(r'हिस्से का मालिक (?=का|की|के|से|में|को)', 'हिस्से के मालिक ', s)
    s = re.sub(r'हिस्से का मालिक(?= और [^।;:,]*?(?<![\u0900-\u097F])(?:के|का|की)(?![\u0900-\u097F]))', 'हिस्से के मालिक', s)
    def fem2masc(cl):
        if '\u2063' not in cl: return cl
        for a, b in (('करती', 'करता'), ('देती', 'देता'), ('होती', 'होता'), ('रहती', 'रहता'), ('लाती', 'लाता'), ('बनाती', 'बनाता'), ('चल रही', 'चल रहा'),
                     ('रहेगी', 'रहेगा'), ('होगी', 'होगा'), ('चलेगी', 'चलेगा'), ('बीती', 'बीता'), ('आएगी', 'आएगा'), ('मानी जाती', 'माना जाता')):
            cl = re.sub(rf'(?<![{_D}]){a}(?![{_D}])', b, cl)
        return cl
    s = ''.join(fem2masc(x) for x in re.split(r'([।;:])', s))
    s = re.sub(r'(इस|उस|जिस|अपनी)की ((?:बड़ा |छोटा |बहुत छोटा )?समय\u2063)', lambda m: ('अपना' if m.group(1) == 'अपनी' else m.group(1) + 'का') + ' ' + m.group(2), s)
    s = re.sub(r'(?<![\u0900-\u097F])अपनी ((?:बड़ा |छोटा |बहुत छोटा )?समय\u2063)', r'अपना \1', s)
    s = re.sub(r'(समय\u2063\s+)(?:अच्छी)', r'\1अच्छा', s)
    s = re.sub(r'(?<![\u0900-\u097F])की ((?:बड़ा |छोटा |बहुत छोटा )?समय\u2063)', r'का \1', s)
    s = s.replace('कार्यात्मक शुभ', 'आपकी कुंडली के लिए सहायक').replace('कार्यात्मक पापी', 'आपकी कुंडली के लिए सावधानी वाला').replace('कार्यात्मक रूप से कठोर', 'आपकी कुंडली के लिए सख़्त').replace('कार्यात्मक रूप से सम', 'आपकी कुंडली के लिए सामान्य')
    s = re.sub(r'(?<![\u0900-\u097F])चरण (\d)', r'चौथाई \1', s)
    s = s.replace('(सम)', '(सामान्य हालत)').replace('सम राशि', 'सामान्य राशि').replace('(शत्रु)', '(थोड़ी असहज राशि)').replace('(मित्र)', '(दोस्ताना राशि)').replace('(स्वराशि)', '(अपनी राशि)')
    s = s.replace('इस चरण', 'इस चौथाई')
    s = re.sub(r'कुंडली का मुख्य ग्रह (\S+) (?=(?:से|के|का|की|को|में|पर)(?![\u0900-\u097F]))', r'कुंडली के मुख्य ग्रह \1 ', s)
    s = re.sub(r'हिस्से का (\S+) (?=(?:को|से|में|पर)(?![\u0900-\u097F]))', r'हिस्से के \1 ', s)
    s = s.replace('\u2063', '')
    s = re.sub(r'(?<![{0}])(\S+) उगती राशि(?= का| की| के| में| वाला| वाली)'.format(_D), r'\1 उगती राशि', s)
    return re.sub(r'\s{2,}', ' ', s).strip()

def en(s):
    if not s: return ''
    s = _en_house(s)
    for a, b in EN_WORDS: s = re.sub(a, b, s, flags=re.I)
    s = re.sub(r'\bin in its\b', 'in its', s); s = re.sub(r'-house\b', '-part', s)
    s = re.sub(r'\bpada\b', 'quarter', s); s = re.sub(r'\bis aspected by\b', 'receives the look of', s); s = re.sub(r'\baspected by\b', 'looked at by', s)
    s = re.sub(r'\b(\w+) \1\b', r'\1', s, flags=re.I)
    s = re.sub(r'(^|[.!?]\s+)([a-z])', lambda m: m.group(1) + m.group(2).upper(), s)
    s = re.sub(r'(:\s+)(An|A|The|In|Its|It|Being|Deep|Gains|Energy|Firm|Career|Respect|Restlessness)\b', lambda m: m.group(1) + m.group(2).lower(), s)
    s = re.sub(r';\s+In this\b', '; in this', s); s = re.sub(r'\ba especially\b', 'an especially', s)
    s = re.sub(r'\bbeing functionally tough\b', 'being a planet that needs some care for your rising sign', s, flags=re.I)
    s = re.sub(r'\bfunctionally harsh planets\b', 'planets that need care for your rising sign', s, flags=re.I); s = re.sub(r', neutral\)', ', ordinary state)', s)
    s = re.sub(r'\bbeing functionally neutral\b', 'being an ordinary planet for your rising sign', s, flags=re.I)
    s = re.sub(r'\bfunctionally tough\b', 'in need of some care for your rising sign', s, flags=re.I)
    s = re.sub(r'\b([Aa])n (?!hour|honest|heir)(?=[bcdfghjklmnpqrstvwxyz])', lambda m: m.group(1) + ' ', s)   # 'an less comfortable' -> 'a less comfortable'
    return re.sub(r'\s{2,}', ' ', s).strip()
