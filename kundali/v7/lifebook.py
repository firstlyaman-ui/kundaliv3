"""V7 Life Book: warm, written chapters generated from the existing engine.

The calculations (dashas, rectification, Varshphal, KP, windows) stay in
report_v7.py and extra.py. This module only turns those results into prose.
Reader-facing text has no confidence scores, percentages, or jargon-heavy
tables. Certainty, when needed, is a phrase such as "strongly indicated"
or "a weaker indication". Year quality is stated plainly as favourable, mixed, or difficult.
"""
from __future__ import annotations
import datetime as dt
import html as _h
import json
import zlib

from ..engine import LORD, NAK, NAK_HI, PL, SIGNS_HI
from ..lex import SIGN_EN, MON_EN
from .tech import calibrated_tone, season_label, events_once_per_stage, CHAPTER_PRACTICE, appendix_css

MON_HI = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून",
          "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]

def _x(s):
    return _h.escape(str(s), quote=False)

def _pick(key, variants):
    if not variants:
        return ""
    n = zlib.adler32(str(key).encode("utf-8", "replace")) % len(variants)
    return variants[n]

def _tone(conf=None, tag=None, grade=None, total=None, nsys=0, failed=False):
    """A plain-language certainty phrase, calibrated to base rates. Never a number."""
    return calibrated_tone(total=total, nsys=nsys, tag=tag, conf=conf, grade=grade, failed=failed)

def _tone_of(w, grade=None):
    if not w:
        return _tone(grade=grade)
    return _tone(w.get("conf"), w.get("tag"), grade=grade, total=w.get("total"),
                 nsys=w.get("nsys") or 0, failed=w.get("failed_soften"))

def _tone_en(t):
    return {"strong": "strongly indicated", "clear": "a clear leaning", "mild": "a weaker indication"}[t]

def _tone_hi(t):
    return {"strong": "स्पष्ट रूप से इंगित", "clear": "एक साफ़ झुकाव", "mild": "एक कमज़ोर संकेत"}[t]

def _year_q(grade):
    """Quality of a year or stretch: favourable, mixed, or difficult. Not a certainty word."""
    if grade == "strong":
        return "अनुकूल", "favourable"
    if grade == "weak":
        return "कठिन", "difficult"
    return "मिश्रित", "mixed"

def _tm(d):
    return f"{d.hour:02d}:{d.minute:02d}"

def _age(birth, when):
    return max(0, int((when - birth).days / 365.25))

def _md_spans(D, start, end):
    out = []
    for a, b, k in D.lv[1]:
        lo, hi = max(a, start), min(b, end)
        if lo < hi:
            out.append((lo, hi, k[0] if isinstance(k, tuple) else k))
    return out

def _years_in(years, lo, hi):
    return [y for y in years if lo <= y["start"] < hi]

PLANET_EN = {
    "Sun": "a chapter of visibility, responsibility and being seen for your work",
    "Moon": "a chapter of feelings, home, and the people you care for",
    "Mars": "a chapter of drive, effort and the courage to take a stand",
    "Mercury": "a chapter of learning, speaking, trade and moving ideas along",
    "Jupiter": "a chapter of growth, guidance, and room to expand",
    "Venus": "a chapter of comfort, affection, art and the bonds you enjoy",
    "Saturn": "a chapter of patience, duty and building something that lasts",
    "Rahu": "a chapter of unusual turns, far horizons and a restless push forward",
    "Ketu": "a chapter of letting go, inner work, and finding what still matters",
}
PLANET_HI = {
    "Sun": "पहचान, जिम्मेदारी और अपने काम के लिए दिखने का अध्याय",
    "Moon": "भाव, घर और जिनकी आपको परवाह है, उनका अध्याय",
    "Mars": "उद्यम, मेहनत और खड़े होने के साहस का अध्याय",
    "Mercury": "सीखने, बोलने, व्यापार और विचारों को आगे बढ़ाने का अध्याय",
    "Jupiter": "विकास, मार्गदर्शन और फैलने की जगह का अध्याय",
    "Venus": "सुख, स्नेह, कला और प्रिय संबंधों का अध्याय",
    "Saturn": "धैर्य, कर्तव्य और टिकाऊ चीज बनाने का अध्याय",
    "Rahu": "अनूठे मोड़, दूर क्षितिज और बेचैन आगे बढ़ने का अध्याय",
    "Ketu": "छोड़ने, भीतर की साधना और जो सच में मायने रखता है उसे पाने का अध्याय",
}

LAGNA_EN = {
    0: "You come across as a starter — direct, warm, and ready to take the first step. Praise helps you, and so does a clear goal. Your struggle is often patience: you may begin many things before staying with one of them long enough.",
    1: "You come across as steady and comforting. You like things to feel settled — a good meal, a trusted circle, a room that feels like yours. Your gift is loyalty. Your struggle is change: when life asks you to move on, you may hold on a little longer than you need to.",
    2: "You come across as curious and quick. You notice more than you say, and you think on your feet. Conversation, variety and clever work suit you. Your struggle is scatter: too many threads at once can leave you tired and unfinished.",
    3: "You come across as caring, protective, and more private than people first assume. Home and the people you love sit at the centre of your choices. Your gift is devotion. Your struggle is taking every mood to heart, including those that are not yours to carry.",
    4: "You come across as warm and noticeable. You like to do things well and to be recognised for it. Your gift is courage with style. Your struggle is pride: a slight can stay with you, and rest can feel like a luxury you have not earned.",
    5: "You come across as thoughtful and exact. You prefer to do a job properly rather than loudly. Your gift is discernment. Your struggle is over-thinking, and being harder on yourself than anyone else would be.",
    6: "You come across as fair-minded and graceful with people. You like balance — in work, in love, in the way a day is spent. Your gift is seeing both sides. Your struggle is delay: you may wait for the perfect moment and miss a good one.",
    7: "You come across as intense, loyal, and not easily fooled. You feel life deeply and remember what matters. Your gift is staying power. Your struggle is trust: you may test people, or keep a hurt longer than it deserves.",
    8: "You come across as hopeful and wide-ranging. You like a bigger picture — a journey, a belief, a future worth walking toward. Your gift is encouragement. Your struggle is follow-through: the next hill can look more interesting than the one you are climbing.",
    9: "You come across as responsible and quietly ambitious. You take work seriously and you respect those who do the same. Your gift is endurance. Your struggle is tightness: you may carry duty so carefully that joy has to ask permission.",
    10: "You come across as independent and original. You think for yourself, and you are often ahead of the room. Your gift is invention. Your struggle is feeling apart: closeness matters to you, but it has to leave you room to breathe.",
    11: "You come across as gentle, imaginative, and more sensitive than the face you show. You pick up the mood of a place quickly. Your gift is compassion. Your struggle is boundaries: you may say yes when you needed a quiet no.",
}

LAGNA_HI = {
    0: "आप आरंभ करने वाले लगते हैं — सीधे, गर्मजोश, और पहला कदम उठाने को तैयार। शाबाशी और साफ लक्ष्य आपको आगे बढ़ाते हैं। आपकी परीक्षा अक्सर धैर्य है: बहुत सी बातें शुरू होकर एक पर टिक नहीं पातीं।",
    1: "आप स्थिर और सुकून देने वाले लगते हैं। आपको चीजें व्यवस्थित अच्छी लगती हैं — अच्छा भोजन, भरोसेमंद लोग, अपना-सा कमरा। आपका गुण वफादारी है। आपकी परीक्षा बदलाव है: जब जीवन आगे बढ़ने को कहे, आप थोड़ा और थामे रहते हैं।",
    2: "आप जिज्ञासु और तेज लगते हैं। कहने से अधिक देखते हैं, और पैरों पर सोचते हैं। बातचीत, विविधता और चतुर काम आपको सूट करते हैं। आपकी परीक्षा बिखराव है: एक साथ बहुत से धागे थका देते हैं।",
    3: "आप देखभाल करने वाले, रक्षा करने वाले, और जितना लोग समझते हैं उससे अधिक निजी लगते हैं। घर और प्रियजन आपके निर्णयों के केंद्र में रहते हैं। आपका गुण समर्पण है। आपकी परीक्षा यह है कि हर मनोदशा को दिल पर ले लेना, जिनमें आपकी अपनी नहीं भी हों।",
    4: "आप गर्मजोश और दिखने वाले लगते हैं। काम को अच्छा करना और उसका सम्मान पाना आपको भाता है। आपका गुण शैली के साथ साहस है। आपकी परीक्षा अभिमान है: एक छोटी ठेस भी रह जाती है, और आराम अनकमाया लग सकता है।",
    5: "आप विचारशील और सटीक लगते हैं। शोर से ज्यादा काम को ठीक-ठाक करना पसंद है। आपका गुण विवेक है। आपकी परीक्षा ज्यादा सोचना है, और अपने प्रति दूसरों से अधिक कठोर होना।",
    6: "आप न्यायप्रिय और लोगों के साथ सौम्य लगते हैं। संतुलन अच्छा लगता है — काम, प्रेम, और दिन बिताने के ढंग में। आपका गुण दोनों पक्ष देखना है। आपकी परीक्षा विलंब है: सही क्षण की राह में अच्छा क्षण निकल सकता है।",
    7: "आप गहरे, वफादार, और आसानी से न भरमाए जाने वाले लगते हैं। जीवन को गहराई से महसूस करते हैं। आपका गुण टिके रहना है। आपकी परीक्षा विश्वास है: आप लोगों को परख सकते हैं, या चोट को जरूरत से अधिक थाम सकते हैं।",
    8: "आप आशावान और दूर तक देखने वाले लगते हैं। बड़ी तस्वीर भाती है — यात्रा, विश्वास, चलने लायक भविष्य। आपका गुण हौसला देना है। आपकी परीक्षा काम को पूरा करना है: अगली पहाड़ी चल रही पहाड़ी से अधिक दिलचस्प लग सकती है।",
    9: "आप जिम्मेदार और चुपचाप महत्वाकांक्षी लगते हैं। काम को गंभीरता से लेते हैं। आपका गुण सहनशक्ति है। आपकी परीक्षा कसना है: कर्तव्य इतनी सावधानी से ढोया जाए कि खुशी को अनुमति माँगनी पड़े।",
    10: "आप स्वतंत्र और मौलिक लगते हैं। अपने तरीके से सोचते हैं, और अक्सर कमरे से आगे रहते हैं। आपका गुण नई बात सोचना है। आपकी परीक्षा अलग महसूस होना है: निकटता चाहिए, पर साँस लेने की जगह के साथ।",
    11: "आप कोमल, कल्पनाशील, और दिखने वाले चेहरे से अधिक संवेदनशील लगते हैं। जगह का मूड जल्दी पकड़ते हैं। आपका गुण करुणा है। आपकी परीक्षा सीमाएँ हैं: जब शांत ना चाहिए था, हाँ निकल सकता है।",
}

HOUSE_STRENGTH_EN = {
    1: "a strong sense of self and of how you meet the world",
    2: "a concern for security, speech and the money that keeps a household steady",
    3: "courage, siblings, short journeys and the will to try",
    4: "home, mother, and the need for a place that feels safe",
    5: "creativity, children, learning, and the affairs of the heart",
    6: "daily work, service, and the effort it takes to stay well and clear of small fights",
    7: "partnership, marriage, and the way you meet the other person",
    8: "deep change, shared resources, and the parts of life that are not public",
    9: "faith, father, teachers, and the longer road",
    10: "profession, status, and what the world sees you do",
    11: "gains, friends, and the hopes you are still walking toward",
    12: "rest, foreign places, and the inner life that does not show on a form",
}
HOUSE_STRENGTH_HI = {
    1: "स्वयं का और दुनिया से मिलने के ढंग का बल",
    2: "सुरक्षा, वाणी और घर चलाने वाले धन की चिंता",
    3: "साहस, भाई-बहन, छोटी यात्राएँ और कोशिश करने की इच्छा",
    4: "घर, माता, और सुरक्षित जगह की जरूरत",
    5: "सृजन, संतान, विद्या और मन के मामले",
    6: "दैनिक काम, सेवा, और स्वस्थ व विवाद-मुक्त रहने का प्रयास",
    7: "साझेदारी, विवाह, और दूसरे व्यक्ति से मिलने का ढंग",
    8: "गहरे बदलाव, साझा संसाधन, और जीवन के वे हिस्से जो सार्वजनिक नहीं",
    9: "श्रद्धा, पिता, गुरु, और लंबी राह",
    10: "पेशा, प्रतिष्ठा, और जो दुनिया आपको करते देखती है",
    11: "लाभ, मित्र, और वे आशाएँ जिनकी ओर आप चल रहे हैं",
    12: "विश्राम, विदेश, और वह भीतरी जीवन जो फॉर्म पर नहीं दिखता",
}

KIND_EN = {
    "marriage": "marriage or a serious partnership",
    "job": "work or a career step",
    "child": "children or the wish for a child",
    "property": "a home, land or a vehicle",
    "move": "a move of city, or time spent abroad",
    "education": "studies or an examination",
    "parent": "a parent",
    "health": "a demanding spell of health",
    "father": "your father or the paternal side",
    "mother": "your mother or the maternal side",
    "siblings": "brothers and sisters",
    "children": "children",
    "income": "income and inflow",
    "lean": "tighter money or repayments",
}
KIND_HI = {
    "marriage": "विवाह या गंभीर रिश्ता",
    "job": "काम या करियर का कदम",
    "child": "संतान या संतान की इच्छा",
    "property": "घर, जमीन या वाहन",
    "move": "शहर बदलना, या विदेश में समय",
    "education": "पढ़ाई या परीक्षा",
    "parent": "माता या पिता",
    "health": "स्वास्थ्य का कठिन दौर",
    "father": "पिता या पितृ-पक्ष",
    "mother": "माता या मातृ-पक्ष",
    "siblings": "भाई-बहन",
    "children": "संतान",
    "income": "आय",
    "lean": "तंगी या कर्ज-चुकौती",
}
CERT_EN = {"sure": "you were sure of the date", "fairly": "you were fairly sure of the date", "approx": "the date was approximate"}
CERT_HI = {"sure": "तारीख का आपको पक्का भरोसा था", "fairly": "तारीख लगभग पक्की थी", "approx": "तारीख अनुमानित थी"}

REMEDY_EN = {
    "Sun": "On a Sunday, offer water to the rising sun if you can, or simply sit quietly in morning light for a few minutes. Help an elder with something practical.",
    "Moon": "Keep one evening a week calmer than the rest — a simple meal, less noise, an early night. A small kindness to a mother or a mother-like person is enough.",
    "Mars": "Give your body a clean outlet: a walk, stretching, or physical work done without anger. Offering a little food or red lentils to someone in need is a traditional, low-cost practice.",
    "Mercury": "Write things down before you speak when a conversation matters. Help a student, or donate a notebook or book.",
    "Jupiter": "Once a week, share a little of what you know, or a little of what you have, with someone who has less. Thursday is a traditional day for this, if it suits you.",
    "Venus": "Bring one beautiful, inexpensive thing into the home — fresh flowers, a clean cloth, music you actually like. Be gentle in speech with the people closest to you.",
    "Saturn": "Do one overdue duty this week and finish it. A small, regular act of service — feeding birds, helping a worker, keeping a promise — suits this chapter better than a grand gesture.",
    "Rahu": "Spend a little less time on screens in the late evening, and a little more on something with your hands. Help someone who is far from home, if you can.",
    "Ketu": "Sit quietly for ten minutes, without trying to solve anything. A simple lamp in a clean corner, lit with a calm mind, is an old and inexpensive practice.",
}
REMEDY_HI = {
    "Sun": "रविवार को, यदि हो सके, उगते सूर्य को जल चढ़ाएँ, या सुबह की रोशनी में कुछ मिनट शांत बैठें। किसी बुजुर्ग की व्यावहारिक मदद करें।",
    "Moon": "सप्ताह की एक शाम बाकी से शांत रखें — सादा भोजन, कम शोर, जल्दी विश्राम। किसी माँ या माँ जैसी व्यक्ति के प्रति छोटी कृपा काफी है।",
    "Mars": "शरीर को साफ निकास दें: सैर, हल्की कसरत, या बिना क्रोध के शारीरिक काम। जरूरतमंद को थोड़ा भोजन या मसूर दाल देना एक पारंपरिक, सस्ता अभ्यास है।",
    "Mercury": "जब बात महत्वपूर्ण हो, बोलने से पहले लिख लें। किसी विद्यार्थी की मदद करें, या एक कॉपी या किताब दें।",
    "Jupiter": "सप्ताह में एक बार, जो जानते हैं या जो है, उसमें से थोड़ा किसी ऐसे से बाँटें जिसके पास कम है। गुरुवार इसके लिए पारंपरिक दिन है, यदि आपको सूट करे।",
    "Venus": "घर में एक सुंदर, सस्ती चीज लाएँ — ताजे फूल, साफ कपड़ा, वह संगीत जो सच में अच्छा लगे। निकट के लोगों से नरम बोलें।",
    "Saturn": "इस सप्ताह एक अधूरा कर्तव्य पूरा करें। छोटी, नियमित सेवा — पक्षियों को दाना, किसी कर्मचारी की मदद, दिया हुआ वचन — बड़े नाटक से बेहतर बैठती है।",
    "Rahu": "देर शाम स्क्रीन पर थोड़ा कम समय दें, हाथ के किसी काम पर थोड़ा अधिक। यदि हो सके, घर से दूर किसी की मदद करें।",
    "Ketu": "दस मिनट शांत बैठें, कुछ सुलझाने की कोशिश किए बिना। साफ कोने में शांत मन से दीया जलाना एक पुराना और सस्ता अभ्यास है।",
}

BOOK_CSS = """
body{margin:0;padding:70px 10px 24px;background:#FBF7F0;color:#2A2118;font:16px/1.65 'Noto Sans','Noto Sans Devanagari',sans-serif;overflow-wrap:anywhere;word-wrap:break-word;max-width:100%}
h2.h,h3.s{break-after:avoid;page-break-after:avoid}
.v7pb tr,.v7lucky,.v7grid tr{break-inside:avoid;page-break-inside:avoid}
.v7grid{width:100%;border-collapse:collapse;margin:3mm 0 4.5mm;font:10pt/1.45 'Noto Sans','Noto Sans Devanagari',sans-serif}
.v7grid th{background:#5E1224;color:#fff;text-align:left;padding:2mm 2.6mm;font-weight:700}
.v7grid td{padding:2mm 2.6mm;border-bottom:0.6pt solid #E3D3B0;vertical-align:top}
.v7grid tbody tr:nth-child(even){background:#FFFDF8}
.v7tag-g{font-weight:700;color:#166534}.v7tag-m{font-weight:700;color:#8a5a0e}.v7tag-s{font-weight:700;color:#991b1b}
@page{size:A4;margin:18mm 15mm 20mm;@bottom-right{content:'Page ' counter(page) ' of ' counter(pages);font:600 9pt 'Noto Sans',sans-serif;color:#6b5a52}}
@page :first{@bottom-right{content:none}}
@media print{body{padding:0!important}.v7mode,.icsbtn,.fb button{display:none!important}details.ht-d[open]{break-inside:avoid}}
*{box-sizing:border-box}
img,svg,table,video{max-width:100%;height:auto}
.v7cover{text-align:center;padding:16mm 6mm 10mm;break-after:page;border:1.4pt solid #5E1224;border-radius:4mm;margin:0 0 8mm;background:linear-gradient(180deg,#fffaf2,#fff)}
.v7cover .t1{font:700 22pt 'Noto Serif','Noto Serif Devanagari',serif;color:#5E1224;margin:0 0 2mm}
.v7cover .t2{font:600 11.5pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#444;margin:0 0 8mm}
.v7cover .nm{font:700 19pt 'Noto Serif','Noto Serif Devanagari',serif;margin:0 0 2mm}
.v7cover .bd{font:10.5pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#333;margin:0 0 6mm}
.v7cover .chw{width:min(78mm,80%);margin:0 auto 6mm}.v7cover .chw svg{width:100%;height:auto}
.v7cover .br{font:700 11pt 'Noto Sans',sans-serif;color:#5E1224;margin-top:6mm}
.v7cover .sm{font:9.5pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#555;margin-top:2mm}
.sec{margin:0 0 8mm;padding:0 2mm;max-width:100%}
h2.h{font:700 15.5pt 'Noto Serif','Noto Serif Devanagari',serif;color:#5E1224;margin:8mm 0 3mm;display:flex;gap:8px;align-items:baseline;flex-wrap:wrap}
h2.h .n{display:inline-flex;min-width:1.4em;color:#8a6a2a;font:700 11pt 'Noto Sans',sans-serif}
h3.s{font:700 12pt 'Noto Serif','Noto Serif Devanagari',serif;color:#3a2a20;margin:5mm 0 2mm}
p,li{font:11pt/1.7 'Noto Sans','Noto Sans Devanagari',sans-serif;margin:0 0 2.4mm}
.prose p{max-width:42em}
.bien{display:block;margin-top:1.5mm;color:#3d342a}
.note,.warn{padding:2.5mm 3.5mm;border-radius:2mm;margin:2mm 0 3mm;background:#fffaf0;border:0.7pt solid #E3D3B0}
.warn{background:#FBF3EE;border-color:#E8C8B8}
.guide{border:1pt solid #E3D3B0;border-radius:3mm;padding:3mm 3.5mm;margin:3mm 0 1mm;background:#FFFDF8;break-inside:avoid}
.guide h3{font:700 10.5pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#5E1224;margin:2mm 0 1mm}
.guide ul{margin:0 0 2mm 5mm;padding:0}
.guide li{margin:0 0 1mm}
.sum{border:1pt solid #E3D3B0;border-radius:3mm;padding:3.5mm 4mm;margin:2mm 0 4mm;background:#FFFDF8;break-inside:avoid}
.sum ol{margin:1mm 0 2mm 5.5mm;padding:0}.sum li{margin:0 0 1.6mm}
.year{margin:0 0 3.5mm;padding:0 0 2mm;border-bottom:0.5pt solid #EDE3D0}
.year .when{font:700 10.5pt 'Noto Serif','Noto Serif Devanagari',serif;color:#5E1224;margin:0 0 1mm}
.stage{margin:0 0 5mm}
.fb{border:.8pt dashed #B8902F;border-radius:2mm;padding:2.5mm 3.5mm;margin:3mm 0;background:#fffaf0}
.fb label{display:flex;gap:8px;align-items:flex-start;margin:1.6mm 0;font:10.5pt/1.45 'Noto Sans','Noto Sans Devanagari',sans-serif;max-width:100%}
.v7pb{width:100%;border-collapse:collapse;margin:3mm 0 4mm;font:10pt/1.5 'Noto Sans','Noto Sans Devanagari',sans-serif}
.v7pb th{background:#5E1224;color:#fff;text-align:left;padding:2.2mm 2.8mm;font-weight:700}
.v7pb td{padding:2.2mm 2.8mm;border-bottom:0.6pt solid #E3D3B0;vertical-align:top;width:50%}
.v7pb tbody tr:nth-child(even){background:#FFFDF8}
.v7toc{border:1pt solid #E3D3B0;border-radius:3mm;padding:3.5mm 4mm;margin:3mm 0 6mm;background:#FFFDF8;break-inside:avoid}
.v7toc-h{font:700 12pt 'Noto Serif','Noto Serif Devanagari',serif;color:#5E1224;margin:0 0 2mm;padding-bottom:1.2mm;border-bottom:0.8pt solid #E3D3B0}
.v7toc-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:1.2mm 5mm}
.v7toc a{display:flex;gap:6px;text-decoration:none;color:#2A2118;font:10pt/1.4 'Noto Sans','Noto Sans Devanagari',sans-serif}
.v7toc a b{min-width:22px;color:#8a6a2a}
@media(max-width:600px){.v7toc-grid{grid-template-columns:1fr}}
.v7lucky{display:grid;grid-template-columns:repeat(4,1fr);gap:2.4mm;margin:2mm 0 3mm}
.v7lucky div{background:#FFFDF8;border:0.8pt solid #E3D3B0;border-radius:2.2mm;padding:2.2mm 2.8mm}
.v7lucky span{display:block;font:600 8.5pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#8a6a2a;text-transform:uppercase}
.v7lucky b{display:block;font:700 10.5pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#5E1224;margin-top:0.8mm}
@media(max-width:600px){.v7lucky{grid-template-columns:repeat(2,1fr)}}
.v7pts{margin:1.5mm 0 3mm 5mm;padding:0}.v7pts li{margin:0 0 1.8mm}
.fb input{margin-top:3px;flex:0 0 auto}
.icsbtn,.lb-bar button{display:inline-block;margin:2mm 2mm 0 0;padding:2mm 4mm;border-radius:99px;background:#5E1224;color:#fff;font:700 9.5pt 'Noto Sans','Noto Sans Devanagari',sans-serif;text-decoration:none;border:0;cursor:pointer}
.lb-bar{position:sticky;top:0;z-index:5;display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:2.5mm 2mm;margin:0 0 4mm;background:#FBF7F0;border-bottom:0.7pt solid #E3D3B0}
.lb-bar .hint{font:9.5pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#555;margin-right:auto}
.lb-bar button{background:#fff;color:#5E1224;border:1pt solid #5E1224;margin:0}
.lb-bar button[aria-pressed=true]{background:#5E1224;color:#fff}
html{scroll-padding-top:72px}
html.lb-brief .lb-d{display:none}
.ht-d{border:1pt solid #E3D3B0;border-radius:3mm;margin:2mm 0;background:#FFFDF8}
.ht-d summary{cursor:pointer;padding:3mm 3.5mm;font:700 11pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#5E1224}
.ht-d[open] summary{border-bottom:0.7pt solid #E3D3B0}
.ht-d>h4,.ht-d>ul,.ht-d>p{margin-left:3.5mm;margin-right:3.5mm}
.ht h4{font:700 10.5pt 'Noto Sans','Noto Sans Devanagari',sans-serif;color:#3a2a20;margin:3mm 0 1mm}
html.lb-detailed .lb-b-only{display:none}
#v7data{display:none}
@media screen and (max-width:640px){
  body{font-size:15px;padding:0 2px}
  .v7cover{padding:10mm 4mm 8mm}
  .v7cover .t1{font-size:24px}
  .v7cover .nm{font-size:21px}
  h2.h{font-size:19px}
  h3.s{font-size:16px}
  p,li{font-size:15px;line-height:1.65}
  .lb-bar{padding:8px 4px}
  .sum,.guide,.fb,.note,.warn{padding:10px}
}
@media print{
  html.lb-brief .lb-d, .lb-d{display:block !important}
  html.lb-brief .lb-b-only, .lb-b-only,.lb-bar{display:none !important}
  body{background:#fff}
  .sec,.guide,.sum,.year,.stage{break-inside:avoid}
  details.ht-d, details.ht-d[open]{display:block}
  details.ht-d > *{display:block !important}
}
""" + appendix_css()

SCRIPT = """
(function(){
  function set(m){
    var r=document.documentElement;
    r.classList.toggle('lb-detailed', m==='detailed');
    r.classList.toggle('lb-brief', m!=='detailed');
    document.querySelectorAll('[data-kv3="view"]').forEach(function(b){
      b.setAttribute('aria-pressed', b.getAttribute('data-view')===m ? 'true' : 'false');
    });
  }
  function bindHtPrint(){
    var r=document.documentElement;
    if (!r || r.getAttribute('data-ht-print-bound')==='1') return;
    r.setAttribute('data-ht-print-bound','1');
    var opened=[];
    window.addEventListener('beforeprint', function(){
      opened=[];
      document.querySelectorAll('details.ht-d:not([open])').forEach(function(d){
        d.setAttribute('open','');
        opened.push(d);
      });
    });
    window.addEventListener('afterprint', function(){
      opened.forEach(function(d){ d.removeAttribute('open'); });
      opened=[];
    });
  }
  bindHtPrint();
  document.addEventListener('click', function(e){
    var b=e.target.closest && e.target.closest('[data-kv3="view"]');
    if (b) set(b.getAttribute('data-view'));
  });
})();
"""

def _guidance(lg, do_hi, do_en, avoid_hi, avoid_en, prac_hi=None, prac_en=None, chapter=None):
    T, P = lg.t, lg.p
    if chapter and chapter in CHAPTER_PRACTICE:
        prac_hi, prac_en = CHAPTER_PRACTICE[chapter]
    rows = [
        (T("क्या करें", "What may help"), do_hi, do_en),
        (T("जहाँ सावधान रहें", "What to be careful with"), avoid_hi, avoid_en),
        (T("एक सादा अभ्यास", "A simple practice"), prac_hi, prac_en),
    ]
    bits = []
    for title, hi, en in rows:
        if isinstance(hi, (list, tuple)):
            items = "".join(f"<li>{P(h, e)}</li>" for h, e in zip(hi, en))
            body = f"<ul>{items}</ul>"
        else:
            body = f"<p>{P(hi, en)}</p>"
        bits.append(f"<h3>{title}</h3>{body}")
    return "<div class=\"guide\">" + "".join(bits) + "</div>"


def _nak_name(lg, cc):
    i = int(cc.pos["Moon"] // (40 / 3))
    i = max(0, min(26, i))
    return lg.t(NAK_HI[i], NAK[i])


def _life_notes(lg, life):
    """Plain sentences from the optional questionnaire. Keep 'You are married' in English."""
    if not life:
        return ""
    P = lg.p
    bits = []
    m = life.get("marital")
    if m == "married":
        bits.append(P("आप विवाहित हैं।", "You are married."))
    elif m == "single":
        bits.append(P("आपने बताया है कि आप अविवाहित हैं।", "You noted that you are single."))
    elif m == "divorced":
        bits.append(P("आपने बताया है कि आपका विवाह समाप्त हो चुका है।", "You noted that a marriage has ended."))
    elif m == "widowed":
        bits.append(P("आपने बताया है कि जीवनसाथी नहीं रहे।", "You noted that you have lost a spouse."))
    job = life.get("job")
    job_en = {"salaried": "You work in a salaried job.", "business": "You work in business.",
              "student": "You are a student.", "homemaker": "You look after the home.",
              "not_working": "You are not working just now.", "retired": "You are retired."}
    job_hi = {"salaried": "आप नौकरी करते हैं।", "business": "आप व्यापार करते हैं।",
              "student": "आप विद्यार्थी हैं।", "homemaker": "आप घर सँभालते हैं।",
              "not_working": "आप इस समय काम नहीं कर रहे।", "retired": "आप सेवानिवृत्त हैं।"}
    if job in job_en:
        bits.append(P(job_hi[job], job_en[job]))
    if life.get("children") is not None:
        n = int(life["children"])
        bits.append(P(f"आपने {n} संतान बताई है।" if n else "आपने संतान नहीं बताई।",
                      f"You have {n} child{'ren' if n != 1 else ''}." if n else "You reported no children."))
    if life.get("siblings") is not None:
        n = int(life["siblings"])
        bits.append(P(f"आपने {n} भाई-बहन बताए हैं।" if n else "आपने भाई-बहन नहीं बताए।",
                      f"You have {n} sibling{'s' if n != 1 else ''}." if n else "You reported no siblings."))
    h = life.get("health")
    if h == "ongoing":
        bits.append(P("आपने एक चल रही स्वास्थ्य-चिंता बताई है। यह पुस्तक निदान नहीं करती; कृपया चिकित्सक से सलाह लें।",
                      "You noted an ongoing health concern. This book does not diagnose; please consult a doctor."))
    elif h == "past_major":
        bits.append(P("आपने पहले एक बड़े स्वास्थ्य-प्रसंग का उल्लेख किया है। यहाँ केवल सामान्य सुझाव हैं; चिकित्सा सलाह चिकित्सक से लें।",
                      "You noted a major health episode in the past. What follows is general guidance only; please consult a doctor for medical advice."))
    if not bits:
        return ""
    return "<p>" + " ".join(bits) + "</p>"


def _mangal(cc):
    h = cc.house("Mars")
    return h in (1, 4, 7, 8, 12), h


def _sade(cc, now, transit_signs):
    moon = cc.sign("Moon")
    _, sat = transit_signs(now)
    diff = (sat - moon) % 12
    if diff in (11, 0, 1):
        phase = {11: "rising", 0: "peak", 1: "setting"}[diff]
        return True, phase
    return False, None


def _kp_phrase(lg, kp, key):
    if not kp or key not in kp:
        return ""
    ans = kp[key]["ans"]
    t = _tone(kp[key].get("conf"))
    theme = lg.t(KIND_HI.get(key, key), KIND_EN.get(key, key))
    if ans == "yes":
        return lg.p(f"इस विषय — {KIND_HI.get(key, key)} — पर कुंडली {_tone_hi(t)} समर्थन दिखाती है।",
                    f"On {theme}, the chart shows " + {"strong": "strong", "clear": "clear", "mild": "weak"}[t] + " support.")
    if ans == "no":
        return lg.p(f"इस विषय — {KIND_HI.get(key, key)} — पर कुंडली कमज़ोर है। प्रगति धीमी या तनावपूर्ण रहने की संभावना है; सामान्य से अधिक मेहनत लगेगी।",
                    f"On {theme}, the chart is weak. Progress is likely to be slow or strained; it will take more work than usual.")
    return lg.p(f"इस विषय — {KIND_HI.get(key, key)} — पर संकेत मिले-जुले हैं। समय और आपके चुनाव दोनों मायने रखेंगे।",
                f"On {theme}, the indications are mixed. Timing and your own choices will both matter.")

def render(lg, inp, L, now, cc, D, C, sav, kp, rect, base, used, birth,
           events, life, feedback, allw, years, ythis, fam, inc, lean, jvb,
           hwins, area_l, area_6, muh, rems, chart_svg, nm_en, nm_hi, place, place_hi,
           MIN_EVENTS=4, tech=None, fit=None):
    tech = tech or {}
    from .authentic import (
        who_you_are_extras, behavior_and_playbook, past_turning_points,
        career_learning_money, hi_to_hinglish,
        partnership_and_market, social_and_competition, mind_and_routine,
        lucky_strip, toc_block, five_year_grid, partner_match_block,
        strength_and_avastha_card, yoga_activation_block, goal_windows_block,
        pratyantar_and_sky_block, numerology_card,
    )
    _is_hl = (L == "hl")
    if _is_hl:
        L = "hi"
    _cur_age_auth = max(0.0, (now - birth).days / 365.25)
    from .extra import BODY_AREA
    from .report_v7 import PRED_KINDS, transit_signs

    T, P = lg.t, lg.p

    def S(key, num, th, te, body):
        n = f'<span class="n">{num}</span>' if num else '<span class="n"></span>'
        return f'<div class="sec" id="{key}"><h2 class="h" id="{key}_h">{n}<span>{T(th, te)}</span></h2>{body}</div>'

    name = _x(T(nm_hi, nm_en) if L != "en" else nm_en)
    lagna, moon, sun = cc.lagna, cc.sign("Moon"), cc.sign("Sun")
    ll = LORD[lagna]
    ll_house = cc.house(ll)
    age_now = _age(birth, now)
    cur = D.at(now)
    md, ad = cur[0], cur[1]
    satn = (tech or {}).get("saturn_now") or {}
    if satn:
        sade_on, sade_phase = bool(satn.get("sade")), satn.get("sade_phase")
        ashtama_on = bool(satn.get("ashtama"))
        kantaka_on = bool(satn.get("kantaka"))
    else:
        sade_on, sade_phase = _sade(cc, now, transit_signs)
        ashtama_on = kantaka_on = False
    mdosha = (tech or {}).get("mangal") or {}
    if mdosha:
        mangal_on = bool(mdosha.get("present")) and mdosha.get("strength") != "cancelled"
        mangal_h = mdosha.get("h_lagna")
        mangal_strength = mdosha.get("strength")
    else:
        mangal_on, mangal_h = _mangal(cc)
        mangal_strength = "full" if mangal_on else "none"

    if rect["done"] and rect["offset"]:
        rect_line = T(f"जन्म-समय आपके बताए प्रसंगों की मदद से {_tm(base)} से {_tm(used)} किया गया।",
                      f"Using the events you shared, the birth time was adjusted from {_tm(base)} to {_tm(used)}.")
    elif rect["done"] and rect.get("conf") in ("medium", "high"):
        rect_line = T("जन्म-समय जाँचा गया: दिया गया समय आपकी घटनाओं से मेल खाता है, इसलिए रखा गया।",
                      "The birth time was checked: it fits the events you entered, so it was kept.")
    elif rect["done"]:
        rect_line = T("जन्म-समय की जाँच में कोई स्पष्ट रूप से बेहतर समय नहीं मिला; दिया गया समय रखा गया, तारीखें ढीले ढंग से पढ़ें।",
                      "The birth-time check found no clearly better time, so the entered time was kept; read the dates loosely.")
    else:
        rect_line = T("जन्म-समय: जैसा आपने दिया।", "Birth time: as entered.")

    cover = (
        f'<div class="v7cover"><div class="t1">{T("जीवन-पुस्तक", "Your Life Book")}</div>'
        f'<div class="t2">{T("V7 · एक लिखी हुई मार्गदर्शिका — संक्षेप या विस्तार में", "V7 · A written life guide, in brief or in detail")}</div>'
        f'<div class="nm">{name}</div>'
        f'<div class="bd">{lg.d(base)} · {_tm(base)} (UTC{"+" if inp["tz"] >= 0 else "-"}{int(abs(inp["tz"])):02d}:{int(round((abs(inp["tz"]) % 1) * 60)):02d}) · {_x(T(place_hi, place))}</div>'
        f'<div class="chw">{chart_svg}</div><div class="sm">{rect_line}</div>'
        f'<div class="br">KundaliV3</div><div class="sm">{T("निजी पुस्तक · तैयार", "A private book · prepared")} {lg.d(now)}</div></div>'
    )

    opening_en, opening_hi = LAGNA_EN[lagna], LAGNA_HI[lagna]
    now_en = f"This period of life is {PLANET_EN.get(ad, PLANET_EN['Jupiter'])}, inside a longer {md} chapter."
    now_hi = f"जीवन का यह समय {PLANET_HI.get(ad, PLANET_HI['Jupiter'])} है, एक लंबे {lg.pl(md)} अध्याय के भीतर।"
    if ythis:
        _qh, _qe = _year_q(ythis["g"]["grade"])
        now_en += f" This year looks {_qe}."
        now_hi += f" यह वर्ष {_qh} दिखता है।"
    asc_deg = float(getattr(cc, "asc", 15.0)) % 30.0
    border_note = ""
    if asc_deg < 1.5 or asc_deg > 28.5:
        border_note = (
            f'<p class="warn" style="margin-top:6px">{P(f"जन्म-समय संवेदनशीलता: आपका लग्न राशि-सीमा से 1.5° के भीतर ({asc_deg:.2f}°) है — 5–10 मिनट के अंतर से भी लग्न बदल सकता है, इसलिए समय-जाँच उपयोगी है।", f"Birth-time sensitivity: your rising sign sits within 1.5° of a sign border ({asc_deg:.2f}°) — even a 5–10 minute clock error can shift the rising sign, so verifying past events helps.")}</p>'
        )
    glance = (
        f'<div class="sec" id="glance"><h2 class="h" id="glance_h"><span class="n"></span><span>{T("पहला पृष्ठ", "A first page")}</span></h2>'
        f'<div class="prose"><p>{P(opening_hi, opening_en)}</p>'
        f'<p>{P(now_hi, now_en)}</p>'
        f'<p>{P("पूरी पुस्तक खुलने पर आपको अतीत, वर्तमान और आगे के वर्ष लिखे मिलेंगे — जो आनंद आया, जो कठिन रहा, और आगे कैसे सँभला जाए। संक्षेप कुछ पृष्ठों में है; विस्तार पूरे अध्यायों में।", "Once the full book is open, you will find the past, the present and the years ahead written out — what was enjoyed, what was hard, and how to meet what comes. The brief is a few pages; the detailed view has full chapters.")}</p>{border_note}</div></div>'
    )

    b1 = (
        f'<div class="prose"><p>{P(f"यह पुस्तक {_x(nm_hi)} के लिए है, जन्म {lg.d(base)}, समय {_tm(base)}, स्थान {_x(place_hi)}।", f"This book is for {_x(nm_en)}, born on {lg.d(base)} at {_tm(base)} in {_x(place)}.")}</p>'
        f'<p>{P(f"लग्न {lg.sg(lagna)} है, चंद्र राशि {lg.sg(moon)}, जन्म-तारा {_nak_name(lg, cc)}। सूर्य {lg.sg(sun)} में है।", f"The rising sign is {lg.sg(lagna)}, the Moon is in {lg.sg(moon)}, and the birth star is {_nak_name(lg, cc)}. The Sun stands in {lg.sg(sun)}.")}</p></div>'
    )
    if not rect["done"]:
        why = {
            "none": ("आपने जीवन की कोई पिछली घटना नहीं दी, इसलिए जन्म-समय की जाँच नहीं की गई। पुस्तक दिए गए समय पर बनी है।",
                     "You did not enter any past life events, so the birth time has not yet been checked against your life. The book uses the time you entered."),
            "few": (f"आपने {rect['n']} घटना दी; समय जाँचने के लिए कम से कम {MIN_EVENTS} चाहिए। इसलिए जाँच नहीं हुई, और पुस्तक दिए गए समय पर बनी है।",
                    f"You entered {rect['n']} event(s); to check the birth time, please add at least {MIN_EVENTS} past events. So the check was not done, and the book uses the time you entered."),
            "bad_dates": ("घटनाओं के वर्ष जन्म के बाद के होने चाहिए; समय की जाँच नहीं की गई।",
                          "Event years must fall after the birth; the birth time was not checked."),
        }[rect.get("reason") or "none"]
        b1 += f'<p class="warn">{P(*why)}</p>'
        b1 += f'<p class="lb-d">{P("जन्म-समय में थोड़ा अंतर भी कुछ अध्यायों की तारीखें हिला सकता है। जब चार से छह पक्की घटनाएँ (विवाह, पहली नौकरी, संतान, घर, स्थान-परिवर्तन) दें, पुस्तक समय को लगभग दो घंटे इधर-उधर देखकर मिला सकती है।", "Even a small difference in birth time can shift the dates of some chapters. When you add four to six firm past events (marriage, first job, a child, a home, a move), the book can search about two hours either side and try to match them.")}</p>'
    else:
        if rect["offset"]:
            b1 += f'<p>{P(f"आपने जो घटनाएँ साझा कीं, उनके आधार पर जन्म-समय {_tm(base)} से {_tm(used)} किया गया। खोज लगभग ±2 घंटे के दायरे में हुई। जो तारीखें आपको पक्की थीं, उनका भार अधिक रहा।", f"Using the events you shared, the birth time was adjusted from {_tm(base)} to {_tm(used)}. The search looked about ±2 hours either side. Dates you were sure of carried more weight.")}</p>'
        else:
            if rect.get("conf") in ("medium", "high"):
                b1 += f'<p>{P("आपने जो घटनाएँ साझा कीं, उनकी तुलना कुंडली से की गई, और दिया गया समय पहले से ठीक बैठता था, इसलिए वही रखा गया। खोज लगभग ±2 घंटे के दायरे में हुई।", "The events you shared were compared with the chart, and the time you entered already fitted well, so it was kept. The search looked about ±2 hours either side.")}</p>'
            else:
                b1 += f'<p class="warn">{P("आपकी घटनाओं से जन्म-समय को स्पष्ट रूप से बेहतर करने वाला कोई समय नहीं मिला, इसलिए दिया गया समय रखा गया। इसका अर्थ यह नहीं कि समय सही सिद्ध हुआ — तारीखों को ढीले ढंग से पढ़ें, और पक्की तारीखें जोड़ने पर जाँच फिर कीजिए।", "No time inside the search range fitted your events clearly better, so the time you entered was kept. That does not prove the time is right — read the dates loosely, and add firmer dates to run the check again.")}</p>'
        if events:
            ev_lines = []
            for e in events:
                k = e.get("kind")
                cert = e.get("certainty") or ""
                extra = ""
                if cert in CERT_EN:
                    extra = " — " + lg.t(CERT_HI[cert], CERT_EN[cert])
                mon = f" {lg.t(MON_HI[e['month']-1], MON_EN[e['month']-1])}" if e.get("month") else ""
                fk = next((f for f in (fit or []) if f["kind"] == k and f["year"] == e["year"] and f.get("month") == e.get("month")), None)
                fx = ""
                if fk is not None:
                    fx = " — " + (lg.t("कुंडली इस समय को समर्थन देती है", "the chart supports this period") if fk["ok"] else lg.t("कुंडली इस समय की ओर साफ़ इशारा नहीं करती", "the chart does not clearly point to this period"))
                ev_lines.append(f'<li>{lg.t(KIND_HI.get(k, k), KIND_EN.get(k, k))} · {e["year"]}{mon}{extra}{fx}</li>')
            if fit:
                n_ok = sum(1 for f in fit if f["ok"]); exp = sum(f["base"] for f in fit)
                fit_en = (f"Of the {len(fit)} events you entered, the chart supports {n_ok}; by pure chance about {exp:.1f} would be expected to match. "
                          "This is an honest check of the book against your life: if the match is close to chance, read every date below loosely.")
                fit_hi = (f"आपकी बताई {len(fit)} घटनाओं में से कुंडली {n_ok} को समर्थन देती है; केवल संयोग से लगभग {exp:.1f} के मिलने की आशा होती। "
                          "यह पुस्तक की आपके जीवन से ईमानदार जाँच है: यदि मेल संयोग के आसपास हो, तो नीचे की तारीखें ढीले ढंग से पढ़ें।")
                ev_lines.append(f'<li><b>{P(fit_hi, fit_en)}</b></li>')
            b1 += f'<p>{P("आपने ये घटनाएँ बताईं:", "Events you entered:")}</p><ul>{"".join(ev_lines)}</ul>'
    b1 += _life_notes(lg, life)
    janma = S("janma", "1", "जन्म की बात और समय की जाँच", "Your birth details, and a check of the time", b1)

    bar = (
        f'<div class="lb-bar" role="group" aria-label="{T("संक्षेप या विस्तार", "Brief or detailed")}">'
        f'<span class="hint">{T("पढ़ने का ढंग चुनें। छपाई और PDF में पूरी पुस्तक आती है।", "Choose how you would like to read. Print and PDF always include the full book.")}</span>'
        f'<button type="button" data-kv3="view" data-view="brief" aria-pressed="true">{T("संक्षेप", "Brief")}</button>'
        f'<button type="button" data-kv3="view" data-view="detailed" aria-pressed="false">{T("विस्तार", "Detailed")}</button></div>'
    )

    top = []
    for kd in PRED_KINDS:
        futw = [w for w in allw.get(kd, []) if not w.get("past")]
        if futw:
            top.append((kd, futw[0]))
    top = sorted(top, key=lambda x: (0 if x[1].get("tag") == "very_strong" else 1 if x[1].get("conf") == "high" else 2, x[1]["start"]))[:5]
    sum_items = []
    for kd, w in top:
        t = _tone_of(w)
        when = lg.ym(w["start"]) if (w["start"].year, w["start"].month) == (w["end"].year, w["end"].month) else f'{lg.ym(w["start"])}–{lg.ym(w["end"])}'
        sum_items.append(P(f'{when}: {KIND_HI[kd]} — {_tone_hi(t)}।',
                           f'{when}: {KIND_EN[kd]} — {_tone_en(t)}.'))
    if not sum_items and ythis:
        _qh, _qe = _year_q(ythis["g"]["grade"])
        sum_items.append(P(f"यह वर्ष {_qh} दिखता है।", f"This year looks {_qe}."))
    rem_ps = []
    for kind, planet in (rems or [])[:3]:
        rem_ps.append(P(REMEDY_HI.get(planet, REMEDY_HI["Jupiter"]), REMEDY_EN.get(planet, REMEDY_EN["Jupiter"])))
    ics_btn = f'<p><a class="icsbtn" href="#" data-kv3="ics">{T("मुख्य तिथियाँ कैलेंडर में डाउनलोड करें", "Download a calendar of the key dates")}</a></p>'
    bsum = (
        f'<div class="sum prose"><p>{P("यह एक पृष्ठ का सार है। विस्तार में हर अध्याय पूरी तरह लिखा है।", "This is a one-page summary. The detailed view writes each chapter in full.")}</p>'
        f'<h3 class="s">{T("आगे की पाँच मुख्य बातें", "Five windows ahead")}</h3>'
        f'<ol>{"".join(f"<li>{x}</li>" for x in sum_items)}</ol>'
        f'<h3 class="s">{T("तीन सादे अभ्यास", "Three simple practices")}</h3>'
        f'<ol>{"".join(f"<li>{x}</li>" for x in rem_ps)}</ol>'
        f'<p>{P("यदि समय अभी कठिन चल रहा है, तो अध्याय 4ख देखें।", "If times are hard right now, see chapter 4b.")} <a href="#hardtimes_h">↓</a></p>'
        f"{ics_btn}</div>"
    )
    ssum = S("summary", "", "एक पृष्ठ का सार", "A one-page summary", bsum)

    dign = cc.dignity(ll) if hasattr(cc, "dignity") else ""
    struggle_extra_en = struggle_extra_hi = ""
    if dign in ("exalted", "own", "moolatrikona"):
        struggle_extra_en = " The lord of your rising sign is at ease, which often shows as a natural confidence in the way you begin things."
        struggle_extra_hi = " लग्न-स्वामी आराम में है, जिससे काम शुरू करने में स्वाभाविक भरोसा दिखता है।"
    elif dign in ("debilitated", "enemy"):
        struggle_extra_en = " The lord of your rising sign is under some pressure, which can feel like self-doubt even when you are capable. Kindness toward yourself is not a luxury here; it is part of the work."
        struggle_extra_hi = " लग्न-स्वामी कुछ दबाव में है, जिससे क्षमता होने पर भी आत्म-संदेह हो सकता है। अपने प्रति कोमलता यहाँ विलास नहीं, काम का हिस्सा है।"
    you_body = (
        f'<div class="prose"><p>{P(opening_hi + struggle_extra_hi, opening_en + struggle_extra_en)}</p>'
        f'<p>{P(f"लग्न-स्वामी {lg.pl(ll)} जीवन के इस क्षेत्र की ओर भी खींचता है: {HOUSE_STRENGTH_HI[ll_house]}।", f"The lord of the rising sign, {lg.pl(ll)}, also pulls toward {HOUSE_STRENGTH_EN[ll_house]}.")}</p>'
        f'<p class="lb-d">{P(f"{lg.sg(moon)} में चंद्रमा भीतरी मौसम को रंग देता है — कैसे आराम करते हैं, कैसे जुड़ते हैं, कठिन सप्ताह के बाद कैसे संभलते हैं।", f"The Moon in {lg.sg(moon)} colours the inner weather — how you rest, how you attach, how you recover after a hard week.")}</p>'
        f'<p class="lb-d">{P("नीचे लिखी शक्तियाँ और परीक्षाएँ स्वभाव के संकेत हैं, ठप्पा नहीं। आप इन्हें इस्तेमाल कर सकते हैं, और जहाँ चाहिए, इन्हें नरम भी कर सकते हैं।", "The strengths and struggles below are a reading of nature, not a stamp. You can use them, and where needed, you can soften them.")}</p></div>'
    )
    you_body += strength_and_avastha_card(tech, lg, P, T) + yoga_activation_block(tech, D, birth, now, lg, P, T)
    goods, hards = [], []
    _DEB = {"Sun": 6, "Moon": 7, "Mars": 3, "Mercury": 11, "Jupiter": 9, "Venus": 5, "Saturn": 0}
    _STRONG_MAL = {"Mars": (0, 7, 9), "Saturn": (9, 10, 6)}      # own / exalted signs: strength, not a burden
    def _hurt(pln):
        """A benefic that is debilitated, or in the same sign as Saturn, Mars, Rahu or Ketu, is not counted as a plain strength."""
        sg = cc.sign(pln)
        if _DEB.get(pln) == sg: return True
        return any(cc.sign(m) == sg for m in ("Saturn", "Mars", "Rahu", "Ketu") if m != pln)
    for pln in ("Jupiter", "Venus", "Mercury", "Moon", "Sun"):
        h = cc.house(pln)
        if h in (1, 4, 5, 7, 9, 10, 11) and not _hurt(pln):
            goods.append((pln, h))
    # Saturn / Mars / Rahu / Ketu in the 3rd, 6th, 10th and 11th are classically helpful (upachaya), so the 6th is no longer listed as a burden
    for pln in ("Saturn", "Mars", "Rahu", "Ketu"):
        h = cc.house(pln)
        if h in (1, 4, 7, 8, 12) and cc.sign(pln) not in _STRONG_MAL.get(pln, ()):
            hards.append((pln, h))
    _hard_houses = {h for _, h in hards}
    goods = [(pl, h) for pl, h in goods if h not in _hard_houses]   # one house is not both a strength and a care point
    def _group(pairs):
        order, g = [], {}
        for pln, h in pairs:
            if h not in g:
                order.append(h); g[h] = []
            if pln not in g[h]:
                g[h].append(pln)
        return [(h, g[h]) for h in order]
    if goods:
        parts_hi, parts_en = [], []
        for h, pls in _group(goods)[:3]:
            names_hi = ", ".join(lg.pl(x) for x in pls)
            names_en = ", ".join(lg.pl(x) for x in pls)
            parts_hi.append(f"{HOUSE_STRENGTH_HI[h]} ({names_hi} के कारण)")
            parts_en.append(f"{HOUSE_STRENGTH_EN[h]} (through {names_en})")
        g_hi = "आपकी शक्तियों में शामिल है: " + "। ".join(parts_hi) + "।"
        g_en = "Among your strengths: " + "; ".join(parts_en) + "."
        you_body += f"<p>{P(g_hi, g_en)}</p>"
    if hards:
        parts_hi, parts_en = [], []
        for h, pls in _group(hards)[:3]:
            parts_hi.append(HOUSE_STRENGTH_HI[h])
            parts_en.append(HOUSE_STRENGTH_EN[h])
        h_hi = "जिन जगहों पर अधिक कोमलता चाहिए: " + "। ".join(parts_hi) + "। ये दोष का डर नहीं, ध्यान देने के क्षेत्र हैं।"
        h_en = "Places that ask for more care: " + "; ".join(parts_en) + ". These are areas of attention, not a reason to be afraid."
        you_body += f"<p>{P(h_hi, h_en)}</p>"
    you_body += who_you_are_extras(cc, _cur_age_auth, P, T)
    you_body += behavior_and_playbook(cc, _cur_age_auth, P, T)
    sixth = (tech or {}).get("sixth")
    if sixth:
        you_body += f'<p>{P(sixth[0], sixth[1])}</p>'
    you_body += _guidance(
        lg,
        ["अपने स्वभाव की शक्ति को रोज के छोटे निर्णयों में इस्तेमाल करें।", "जहाँ संदेह हो, एक भरोसेमंद मित्र से बात करें, अकेले न उलझें।"],
        ["Use your natural strength in small daily decisions, not only in large ones.", "Where you doubt yourself, speak to a trusted person rather than turning it over alone."],
        ["अपनी परीक्षा को दोष न बनाएँ, और न ही दूसरों से तुलना करें।", "थकान के दिन बड़े वादे न करें।"],
        ["Do not turn a struggle into a harsh label on yourself, or into a comparison with others.", "On tired days, do not make large promises."],
        REMEDY_HI.get(ll, REMEDY_HI["Jupiter"]),
        REMEDY_EN.get(ll, REMEDY_EN["Jupiter"]),
        chapter="you",
    )
    syou = S("you", "2", "आप कौन हैं", "Who you are", you_body)

    stages = [
        ("childhood", 0, 12, "बचपन", "Childhood"),
        ("education", 12, 22, "शिक्षा के वर्ष", "The years of education"),
        ("career", 18, 32, "काम की शुरुआत", "The start of work"),
        ("marriage", 20, 40, "रिश्ते और विवाह", "Relationships and marriage"),
        ("family", 25, 50, "परिवार का बनना", "Making a family"),
    ]
    past_html = [f'<div class="prose"><p>{P("यह अध्याय अतीत को जीवन के चरणों में बाँटता है — क्या आनंद रहा और क्या कष्ट रहा। यह स्मृति का स्थान नहीं लेता। जहाँ आपने घटनाएँ बताई हैं, उन्हें यहाँ जोड़ा गया है, ताकि आप अपनी पुस्तक को अपने जीवन से मिलाएँ।", "This chapter tells the past in life stages — what was enjoyed, and what was hard. It does not replace your memory. Where you entered events, they are woven in, so you can check this book against your life.")}</p></div>']
    for key, a0, a1, thi, ten in stages:
        lo = birth + dt.timedelta(days=365.25 * a0)
        hi = birth + dt.timedelta(days=365.25 * a1)
        if lo > now:
            continue
        hi_c = min(hi, now)
        band = _years_in(years, lo, hi_c)
        if not band and age_now < a0:
            continue
        strong = sum(1 for y in band if y["g"]["grade"] == "strong")
        weak = sum(1 for y in band if y["g"]["grade"] == "weak")
        n = max(1, len(band))
        _sidx = [x[0] for x in stages].index(key)
        _tl = ten[0].lower() + ten[1:]
        if strong >= weak and strong >= n / 4:
            enjoyed_en = f"This stage ({_tl}) looks, in the chart, like one in which effort often found some reward — a time you may remember with warmth, even if it was not simple."
            enjoyed_hi = f"कुंडली में यह चरण ({thi}) ऐसा लगता है जिसमें मेहनत को अक्सर कुछ फल मिला — भले सरल न रहा हो, यादों में गर्मी हो सकती है।"
            _sv = [("Even so, no chapter is only light. There would have been tests of patience, and days that asked more than they gave.",
                    "फिर भी कोई अध्याय केवल उजाला नहीं होता। धैर्य की परीक्षाएँ रही होंगी, और ऐसे दिन जब माँग देने से अधिक थी।"),
                   ("Even a kind stretch has heavier days; some of them here probably asked for more patience than you felt you had.",
                    "अच्छे दौर में भी भारी दिन होते हैं; यहाँ कुछ ने शायद आपकी सोच से अधिक धैर्य माँगा होगा।"),
                   ("No stage is only light — here too there were probably weeks of waiting, and effort that went unseen.",
                    "कोई चरण केवल उजला नहीं होता — यहाँ भी शायद प्रतीक्षा के सप्ताह रहे, और ऐसा प्रयास जो दिखा नहीं।"),
                   ("It would be unusual if this stretch had no worry in it; a few of its good years likely came with a cost.",
                    "यदि इस दौर में कोई चिंता न रही हो तो यह असामान्य होगा; इसके कुछ अच्छे वर्षों की शायद कोई कीमत भी रही।")]
            suffered_en, suffered_hi = _sv[_sidx % len(_sv)]
        elif weak > strong:
            enjoyed_en = "Joy in this stage may have come in pockets — a person, a place, a small victory — rather than as a long easy stretch."
            enjoyed_hi = "इस चरण में आनंद टुकड़ों में आया होगा — कोई व्यक्ति, कोई जगह, कोई छोटी जीत — लंबे सहज विस्तार की तरह नहीं।"
            suffered_en = "The chart leans toward this having been a testing stretch: delays, worries, or a sense of carrying more than your share. If that is how you remember it, you were not imagining the weight."
            suffered_hi = "कुंडली इस ओर झुकती है कि यह एक परीक्षा का समय रहा: विलंब, चिंता, या हिस्से से अधिक बोझ। यदि आपकी स्मृति ऐसी है, तो वह बोझ आपकी कल्पना नहीं था।"
        else:
            enjoyed_en = f"This stage ({_tl}) looks mixed: some years that opened, some that asked you to wait. Many people recognise their twenties or their childhood in just this way."
            enjoyed_hi = f"यह चरण ({thi}) मिला-जुला लगता है: कुछ वर्ष खुले, कुछ ने प्रतीक्षा करवाई। बहुत से लोग अपने बचपन या युवा वर्षों को इसी तरह पहचानते हैं।"
            suffered_en = "The harder years in this chapter were probably not dramatic so much as tiring. Kindness toward that younger self is part of reading this book well."
            suffered_hi = "इस अध्याय के कठिन वर्ष शायद नाटकीय कम, थकाने वाले अधिक रहे। उस युवा स्वयं के प्रति कोमलता, इस पुस्तक को ठीक से पढ़ने का हिस्सा है।"
        stage_events = events_once_per_stage(events or [], stages, birth, now)
        evs = stage_events.get(key) or []
        ev_p = ""
        if evs:
            bits_en = [f'{KIND_EN.get(e["kind"], e["kind"])} in {e["year"]}' for e in evs]
            bits_hi = [f'{e["year"]} में {KIND_HI.get(e["kind"], e["kind"])}' for e in evs]
            ev_p = f'<p>{P("आपने इस चरण में ये प्रसंग बताए: " + ", ".join(bits_hi) + "। जहाँ कुंडली भी उसी ओर इशारा करती है, वह मेल ध्यान देने लायक है।", "You noted these events in this stage: " + ", ".join(bits_en) + ". Where the chart points the same way, that agreement is worth noticing.")}</p>'
        lords = _md_spans(D, lo, hi_c)
        lord_p = ""
        if lords:
            # exact dasha-change months, not only the lord names
            bits_en, bits_hi = [], []
            for a, b, pln in lords[:4]:
                bits_en.append(f"{lg.pl(pln)} from {lg.ym(a)}")
                bits_hi.append(f"{lg.pl(pln)} {lg.ym(a)} से")
            names = ", ".join(lg.pl(pln) for _, _, pln in lords[:3])
            lord_p = f'<p class="lb-d">{P("इस चरण के बड़े अध्याय " + names + " के थे। दशा-परिवर्तन: " + ", ".join(bits_hi) + "।", "The longer chapters of this stage were of " + names + ". Period changes: " + ", ".join(bits_en) + ".")}</p>'
        past_html.append(
            f'<div class="stage" id="past-{key}"><h3 class="s">{T(thi, ten)}</h3>'
            f'<p>{P(enjoyed_hi, enjoyed_en)}</p>'
            f'<p>{P(suffered_hi, suffered_en)}</p>{ev_p}{lord_p}</div>'
        )
    if age_now >= 50:
        lo = birth + dt.timedelta(days=365.25 * 50)
        if lo < now:
            past_html.append(
                f'<div class="stage"><h3 class="s">{T("पचास के बाद", "After fifty")}</h3>'
                f'<p>{P("इस चरण में कुंडली अक्सर फल की ओर मुड़ती है — पहले बोए काम का परिणाम, परिवार की जिम्मेदारी, और यह प्रश्न कि आगे क्या रखें और क्या हल्का करें।", "In this stage the chart often turns toward the harvest — the result of work already sown, family duty, and the question of what to keep and what to put down.")}</p></div>'
            )
    past_html.append(_guidance(
        lg,
        ["अतीत की अच्छाई को नाम दें — एक व्यक्ति, एक कौशल, एक बचा हुआ संबंध।", "जो कष्ट रहा, उसे बिना सजा के देखें: उससे क्या सीखा, अब क्या नहीं दोहराना।"],
        ["Name what was good in the past — a person, a skill, a relationship that survived.", "Look at what was hard without passing a sentence: what it taught you, and what you will not repeat."],
        ["पुरानी चोट को वर्तमान के हर नए मौके पर न डालें।", "जिन वर्षों को आपने बर्बाद माना, उन्हें केवल हानि न मानें।"],
        ["Do not pour an old hurt onto every new chance in the present.", "Do not treat the years you once called wasted as only a loss."],
        REMEDY_HI.get(md, REMEDY_HI["Moon"]),
        REMEDY_EN.get(md, REMEDY_EN["Moon"]),
        chapter="past",
    ))
    past_html.insert(-1, past_turning_points(D, birth, now, P, T))
    spast = S("past", "3", "अब तक की कहानी", "The story so far", "".join(past_html))

    pres = [f'<div class="prose"><p>{P(now_hi, now_en)}</p>']
    if ythis:
        _qh, _qe = _year_q(ythis["g"]["grade"])
        pres.append(f'<p>{P(f"यह वर्ष {_qh} है।", f"This year is {_qe}.")}</p>')
    happening = []
    for kd, ws in allw.items():
        for w in ws:
            if w["start"] <= now < w["end"]:
                happening.append((kd, w))
    if happening:
        bits = []
        for kd, w in happening:
            t = _tone_of(w)
            hi_s, en_s = season_label(w["start"], w["end"])
            bits.append(P(f'{KIND_HI[kd]} इस समय {_tone_hi(t)} चल रहा है ({hi_s})।',
                          f'{KIND_EN[kd].capitalize()} is {_tone_en(t)} in this period ({en_s}).'))
        pres.append("<p>" + " ".join(bits) + "</p>")
    else:
        pres.append(f'<p>{P("इस समय कोई बड़ी घटना-खिड़की चल नहीं रही। इसका अर्थ यह नहीं कि वर्ष हल्का है; यह केवल इतना है कि कोई एक विषय अभी हावी नहीं है।", "You are not in the middle of a major event-window right now. That does not make the year easy; it only means no single subject is dominating this stretch.")}</p>')
    if sade_on and sade_phase:
        ph_en = {"rising": "in its early stretch", "peak": "at a more demanding stretch", "setting": "in its later stretch"}.get(sade_phase, "")
        ph_hi = {"rising": "अपने आरंभिक हिस्से में", "peak": "एक अधिक माँग वाले हिस्से में", "setting": "अपने बाद के हिस्से में"}.get(sade_phase, "")
        pres.append(f'<p>{P(f"शनि इस समय चंद्रमा के पास के मार्ग पर है ({ph_hi}) — साढ़े साती। यह प्रायः भारी, धीमा, थकाने वाला और अकेला समय होता है। बोझ असली होता है; इसे हल्का चरण न समझें। शरीर और मन को पहले से अधिक विश्राम चाहिए।", f"Saturn is presently on a path close to the Moon ({ph_en}) — Sade Sati. This is often a heavy, slow, tiring and lonely stretch. The strain is real; do not read it as a mild phase. The body and the mind will need more rest than usual.")}</p>')
    if ashtama_on:
        pres.append(f'<p>{P("शनि इस समय चंद्र से आठवें स्थान पर है (अष्टम शनि)। यह प्रायः तनाव, रुकावट और भीतरी दबाव का समय होता है। इसे शाप या बेचने योग्य भय न बनाएँ, और इसे हल्के चरण की तरह भी न पढ़ें।", "Saturn is in the 8th from the Moon (Ashtama Shani). This is often a period of strain, blockage and inward pressure. It is not a curse to be sold as fear, and it is not a mild phase either.")}</p>')
    if kantaka_on:
        pres.append(f'<p>{P("शनि चंद्र से चौथे, सातवें या दसवें स्थान पर है (कण्टक शनि)। घर, रिश्ते या काम में तनाव और रुकावट आम हैं। इसे चरण की तरह सँभालें, शाप की तरह नहीं।", "Saturn stands 4th, 7th or 10th from the Moon (Kantaka Shani). Strain and obstruction in home, a relationship, or work are common in this placement. Meet it as a period to get through, not as a curse.")}</p>')
    _ad_desc = PLANET_EN.get(ad, '')
    pres.append('<p>' + P(f"इस अध्याय को ऐसे सँभालें कि {lg.pl(ad)} जो माँगता है उसका सम्मान हो, और जो फल बाद के वर्ष का है उसे जबरदस्ती न खींचें। सप्ताह में एक ईमानदार कदम, ऐसे बड़े प्लान से बेहतर है जो निभे नहीं।", f"Handle this chapter by honouring what {lg.pl(ad)} asks — {_ad_desc} — without forcing a result that belongs to a later year. One honest step a week is better than a grand plan you cannot keep.") + '</p></div>')
    pres.append(_guidance(
        lg,
        ["आज जो काम आपके हाथ में है, उसे पूरा करें; अगले पाँच वर्षों का पूरा नक्शा एक दिन में न बनाएँ।", "एक ऐसे व्यक्ति से बात रखें जो आपको शांत करता है, उत्तेजित नहीं।"],
        ["Finish the work that is actually in your hands today; do not try to map the next five years in a single sitting.", "Keep a conversation with someone who steadies you, rather than someone who winds you up."],
        ["डर में लिए गए बड़े आर्थिक या रिश्ते के फैसले।", "अपनी तुलना उन लोगों से करना जिनका अध्याय आपका नहीं है।"],
        ["Large money or relationship decisions made mainly from fear.", "Comparing your chapter with people who are in a different one."],
        REMEDY_HI.get(ad, REMEDY_HI["Saturn"]),
        REMEDY_EN.get(ad, REMEDY_EN["Saturn"]),
        chapter="present",
    ))
    spres = S("present", "4", "जीवन का यह अध्याय", "This chapter of your life", "".join(pres))
    from .hardtimes import render_hard_times
    shard = S("hardtimes", "4b", "कठिन समय में", "When times are hard", render_hard_times(lg, D, tech, now, birth))

    fut = [f'<div class="prose"><p>{P("आगे पहले दस वर्ष साल-दर-साल लिखे हैं, फिर उससे आगे के बड़े चरण। ये प्रवृत्तियाँ हैं, वादे नहीं। अनुकूल और कठिन दोनों वर्षों के लिए तैयारी करें।", "First come the next ten years, year by year, and then the broader phases after that. These are tendencies, not promises. Prepare for the difficult years as well as the favourable ones.")}</p></div>']
    y_next = [y for y in years if (not y["past"]) and y["start"].year >= now.year][:10]
    if y_next:
        good = [y for y in y_next if y["g"]["grade"] == "strong"]
        test = [y for y in y_next if y["g"]["grade"] == "weak"]
        brief_en = "Over the next ten years, "
        brief_hi = "अगले दस वर्षों में, "
        if good:
            brief_en += "favourable years include " + ", ".join(str(y["start"].year) for y in good[:4]) + ". "
            brief_hi += "अनुकूल वर्ष हैं " + ", ".join(str(y["start"].year) for y in good[:4]) + "। "
        if test:
            brief_en += "Difficult years include " + ", ".join(str(y["start"].year) for y in test[:4]) + ". "
            brief_hi += "कठिन वर्ष हैं " + ", ".join(str(y["start"].year) for y in test[:4]) + "। "
        if not good and not test:
            brief_en += "the tone looks fairly even — a time for steady work rather than sudden swings."
            brief_hi += "स्वर काफी संतुलित लगता है — अचानक उतार-चढ़ाव से अधिक नियमित काम का समय।"
        fut.append(f'<p class="lb-b-only">{P(brief_hi, brief_en)}</p>')
        for y in y_next:
            evn = y.get("evs") or []
            ev_bit_en = ev_bit_hi = ""
            if evn:
                ks = ", ".join(KIND_EN.get(w["kind"], w["kind"]) for w in evn[:2])
                kh = ", ".join(KIND_HI.get(w["kind"], w["kind"]) for w in evn[:2])
                ev_bit_en = f" Themes that may visit include {ks}."
                ev_bit_hi = f" आने वाले विषयों में {kh} हो सकते हैं।"
            yl = y.get("ylord")
            yl_en = yl_hi = ""
            if yl:
                yl_en = f" The year-lord is {lg.pl(yl)}."
                yl_hi = f" वर्षेश्वर {lg.pl(yl)} हैं।"
            _qh, _qe = _year_q(y["g"]["grade"])
            para_en = f'{y["start"].year} is a {_qe} year.{ev_bit_en}'
            para_hi = f'{y["start"].year} एक {_qh} वर्ष है।{ev_bit_hi}'
            fut.append(
                f'<div class="year lb-d"><div class="when">{y["start"].year} · {T("आयु " + str(y["age"]), "age " + str(y["age"]))}</div>'
                f"<p>{P(para_hi + yl_hi, para_en + yl_en)}</p></div>"
            )
    fut.insert(1, five_year_grid(years, now, P, T) + goal_windows_block(allw, age_now, P, T))
    fut.append(f'<h3 class="s">{T("उसके बाद के बड़े चरण", "Broader phases after that")}</h3>')
    all_phases = _md_spans(D, now, birth + dt.timedelta(days=365.25 * 80))
    seen_l = set()
    for a, b, pln in all_phases[:8]:
        keyp = (pln, a.year)
        if keyp in seen_l:
            continue
        seen_l.add(keyp)
        band = _years_in(years, a, b)
        strong = sum(1 for y in band if y["g"]["grade"] == "strong")
        weak = sum(1 for y in band if y["g"]["grade"] == "weak")
        h_pos = ((cc.varga(pln, 1) - cc.lagna) % 12) + 1 if hasattr(cc, 'varga') else None
        h_focus_en = f" Its main focus falls on {HOUSE_STRENGTH_EN.get(h_pos, 'steady personal growth')}." if h_pos in HOUSE_STRENGTH_EN else ""
        h_focus_hi = f" इसका मुख्य ध्यान {HOUSE_STRENGTH_HI.get(h_pos, 'नियमित प्रगति')} पर रहता है।" if h_pos in HOUSE_STRENGTH_HI else ""
        if strong > weak + 1:
            q_en, q_hi = "a favourable stretch, better for building and for starting work that should last", "अनुकूल समय, बनाने और टिकाऊ काम शुरू करने के लिए"
        elif weak > strong + 1:
            q_en, q_hi = "a difficult stretch: delays, financial strain and heavier duties are likely. Haste will usually cost more than it returns", "कठिन समय: विलंब, आर्थिक तनाव और भारी जिम्मेदारी की संभावना है। जल्दबाजी प्रायः लाभ से अधिक नुकसान करेगी"
        elif strong > weak:
            q_en, q_hi = "a mixed stretch that rewards consistent effort more than sudden leaps", "मिश्रित समय जो अचानक छलांग से अधिक नियमित प्रयास को फल देता है"
        else:
            q_en, q_hi = "a mixed stretch, with both openings and difficult patches", "मिश्रित समय, जिसमें अवसर भी हैं और कठिन हिस्से भी"
        # last listed mahadasha is written as continuing, not as ending
        is_last = (a, b, pln) == (all_phases[:8][-1] if all_phases[:8] else (a, b, pln)) or (b - birth).days >= 365.25 * 78
        when = f"{lg.ym(a)} – {T('जारी', 'continues')} · {lg.pl(pln)}" if is_last else f"{lg.ym(a)} – {lg.ym(b)} · {lg.pl(pln)}"
        fut.append(
            f'<div class="year"><div class="when">{when}</div>'
            f'<p>{P(f"यह {PLANET_HI.get(pln, lg.pl(pln))} है — {q_hi}।{h_focus_hi}", f"This is {PLANET_EN.get(pln, lg.pl(pln))} — {q_en}.{h_focus_en}")}</p></div>'
        )
    fut.append(_guidance(
        lg,
        ["अनुकूल वर्षों में नींव रखें — कौशल, बचत, संबंध।", "कठिन वर्षों के लिए पहले से धन, स्वास्थ्य और समय की सख्त सीमा बाँध लें।"],
        ["In the favourable years, lay foundations — a skill, some savings, a relationship.", "In the difficult years, set hard limits in advance on money, health and time."],
        ["एक कठिन वर्ष को पूरे जीवन का फैसला न मानें।", "एक अच्छे वर्ष में लापरवाह ऋण या अधूरे वादे न लें।"],
        ["Do not treat a hard year as a final judgment on your whole life.", "Do not take careless loans or half-made promises in a good year."],
        REMEDY_HI.get(md, REMEDY_HI["Jupiter"]),
        REMEDY_EN.get(md, REMEDY_EN["Jupiter"]),
        chapter="future",
    ))
    sfut = S("future", "5", "आगे के वर्ष", "The years ahead", "".join(fut))

    def _wins_prose(kd, ws):
        sel = list(ws or [])
        if not sel:
            return ""
        lines = []
        for w in sel[:4]:
            tot = w.get("total")
            if tot is None and w.get("r"):
                tot = (w.get("r") or {}).get("total")
            t = _tone_of(w)
            hi_s, en_s = season_label(w["start"], w["end"])
            when = T(hi_s, en_s)
            soft = ""
            if w.get("failed_soften") and not w.get("past"):
                soft = P(" क्योंकि एक पिछला अनुमान आपके जीवन से नहीं मिला, आगे का संकेत यहाँ कमज़ोर है — अधिक कोमल नहीं।",
                         " Because a past estimate on this subject did not match your life, the forward indication here is weaker — not kinder.")
            if w.get("past"):
                lines.append(P(f"{when} के आसपास {KIND_HI.get(kd, kd)} का समय {_tone_hi(t)} रहा — इसे अपनी स्मृति से मिलाएँ।",
                               f"Around {when}, a period of {KIND_EN.get(kd, kd)} was {_tone_en(t)} — check this against what you remember."))
            else:
                lines.append(P(f"{when} के आसपास {KIND_HI.get(kd, kd)} {_tone_hi(t)} दिखता है।",
                               f"Around {when}, {KIND_EN.get(kd, kd)} looks {_tone_en(t)}.") + soft)
        return "<p>" + " ".join(lines) + "</p>"

    jside = (jvb or {}).get("side") or "mixed"
    stated = (jvb or {}).get("stated")
    if stated == "retired":
        path_en = "You noted that you are retired. What follows is about how work and money may still touch this chapter, not about a new career being required."
        path_hi = "आपने बताया है कि आप सेवानिवृत्त हैं। आगे का लेख इस बारे में है कि काम और धन इस अध्याय को कैसे छू सकते हैं, यह नहीं कि नया करियर जरूरी है।"
    elif stated == "business" or (not stated and jside == "business"):
        path_en = "The chart leans more toward work you shape yourself — business, a practice, or a role with room to decide."
        path_hi = "कुंडली ऐसे काम की ओर अधिक झुकती है जिसे आप स्वयं आकार दें — व्यापार, स्व-अभ्यास, या निर्णय की जगह वाली भूमिका।"
    elif stated == "salaried" or jside == "service":
        path_en = "The chart leans more toward structured work — a role, an organisation, or service with a clear path, including, for some, work of a government or institutional kind."
        path_hi = "कुंडली अधिक व्यवस्थित काम की ओर झुकती है — कोई भूमिका, संस्था, या साफ राह वाली सेवा, जिसमें कुछ लोगों के लिए सरकारी या संस्थागत काम भी आता है।"
    else:
        path_en = "The chart does not force a single path. Both a role in an organisation and work of your own can fit, at different times."
        path_hi = "कुंडली एक ही राह थोपती नहीं। संस्था में भूमिका और अपना काम, दोनों अलग-अलग समय पर बैठ सकते हैं।"
    cf = (tech or {}).get("career") or {}
    field_p = ""
    if cf:
        amk = cf.get("amk")
        field_p = P(
            f"दसवें भाव के स्वामी {lg.pl(cf['lord10'])} हैं, जो {cf['lord10_house']}वें भाव में हैं। अमात्यकारक {lg.pl(amk) if amk else '—'} है, और दशमांश का दसवाँ भाव {cf['field_hi']} की ओर झुकाव दिखाता है।",
            f"The lord of the 10th house is {lg.pl(cf['lord10'])}, sitting in the {cf['lord10_house']}th. The Amatyakaraka is {lg.pl(amk) if amk else '—'}, and the 10th of the Dashamsa leans toward {cf['field_en']}.",
        )
        field_p = f"<p>{field_p}</p>"
    car = [career_learning_money(cc, _cur_age_auth, P, T), f'<div class="prose"><p>{P(path_hi, path_en)}</p>{field_p}']
    car.append(_wins_prose("job", allw.get("job") or []))
    if inc:
        bits = [P(f'{lg.ym(w["start"])}–{lg.ym(w["end"])}: आय का समय {_tone_hi(_tone_of(w))}।',
                  f'{lg.ym(w["start"])}–{lg.ym(w["end"])}: a period of income, {_tone_en(_tone_of(w))}.')
                for w in inc[:4]]
        car.append("<p>" + " ".join(bits) + "</p>")
    if lean:
        bits = [P(f'{lg.ym(w["start"])}–{lg.ym(w["end"])}: इस अवधि में आर्थिक तनाव आने की संभावना है; नया बड़ा कर्ज दबाव बढ़ाएगा।',
                  f'{lg.ym(w["start"])}–{lg.ym(w["end"])}: this period is likely to bring financial strain; a large new loan would add to the pressure.')
                for w in lean[:3]]
        car.append("<p>" + " ".join(bits) + "</p>")
    kp_job = _kp_phrase(lg, kp, "job")
    if kp_job:
        car.append(f'<p class="lb-d">{kp_job}</p>')
    car.append("</div>")
    car.append(partnership_and_market(cc, _cur_age_auth, P, T))
    car.append(_guidance(
        lg,
        ["जो कौशल आपके काम को स्थिर करता है, उसे नियमित समय दें।", "आय के खुले वर्षों में कुछ बचाएँ; तंग वर्षों का इंतजार न करें।"],
        ["Give regular time to the skill that actually steadies your work.", "Put a little aside in the more open income years; do not wait for a tight year to start."],
        ["डर या तुलना में नौकरी छोड़ना, बिना अगली सीढ़ी के।", "ऐसे कर्ज जिनकी किस्त एक कठिन वर्ष में न चल सके।"],
        ["Leaving a job mainly from fear or comparison, with no next step.", "A loan whose monthly EMI would not survive a harder year."],
        REMEDY_HI.get(LORD[(cc.lagna + 9) % 12], REMEDY_HI["Saturn"]),
        REMEDY_EN.get(LORD[(cc.lagna + 9) % 12], REMEDY_EN["Saturn"]),
        chapter="career",
    ))
    scar = S("career", "6", "काम और धन", "Work and money", "".join(car))

    mar = ['<div class="prose">']
    if (life or {}).get("marital") == "married":
        mar.append(f'<p>{P("आप विवाहित हैं। आगे का लेख रिश्ते को सँभालने और गहरे करने के समय के बारे में है, नए विवाह की भविष्यवाणी के बारे में नहीं।", "You are married. What follows is about times that help you care for and deepen the relationship, not a prediction of a new marriage.")}</p>')
    elif (life or {}).get("marital") == "single":
        mar.append(f'<p>{P("आपने अविवाहित बताया है। आगे के समय को रिश्ते और, यदि आप चाहें, विवाह की तैयारी के रूप में पढ़ें।", "You noted that you are single. Read the times ahead as periods for relationship, and for marriage if you want it.")}</p>')
    kp_m = _kp_phrase(lg, kp, "marriage")
    if kp_m:
        mar.append(f"<p>{kp_m}</p>")
    if mangal_on:
        extra = ""
        if mangal_strength == "partial":
            extra = P(" शास्त्रीय दृष्टि से कुछ आंशिक परिहार भी दिखते हैं, इसलिए यह दोष पूरा नहीं, आंशिक है। फिर भी क्रोध और संघर्ष का जोखिम बना रहता है।",
                      " Some classical partial cancellations also appear, so the dosha is partial, not complete. Conflict and temper remain a real risk.")
        elif mangal_strength == "mild":
            extra = P(" यह स्थान पूर्ण मंगल दोष से कमज़ोर है, पर तनाव है; इसे नज़रअंदाज़ न करें।", " This placement is weaker than a full Mangal dosha, but it is still a strain, not something to ignore.")
        mar.append(f'<p>{P("यह पुस्तक मंगल को लग्न, चंद्र और शुक्र से देखती है। इस कुंडली में मंगल दोष वाले स्थान पर है। यह प्रायः संघर्ष, जल्दबाज़ी या निकट संबंधों में तनाव से जुड़ा है। यह विवाह को असंभव नहीं बनाता, पर क्रोध और गर्व यहाँ असली जोखिम हैं, और छिपाने से ईमानदार बात बेहतर है।", "This book looks at Mars from the lagna, the Moon and Venus. In this chart Mars occupies a Mangal-dosha house. That pattern is often linked with conflict, haste, or strain in close relationships. It does not make a marriage impossible, but anger and pride are a real risk here, and honest talk is better than hiding.")}{extra}</p>')
    mar.append(_wins_prose("marriage", allw.get("marriage") or []))
    sp = (tech or {}).get("spouse") or {}
    if sp:
        mar.append(f'<p class="lb-d">{P("सातवें स्वामी " + lg.pl(sp["lord7"]) + " हैं; उपपदा और दारकारक (" + lg.pl(sp.get("darakaraka") or "—") + ") साथी की प्रवृत्ति के संकेत हैं, तथ्य नहीं — ये ग़लत भी हो सकते हैं।", "The 7th lord is " + lg.pl(sp["lord7"]) + "; the Upapada and Darakaraka (" + lg.pl(sp.get("darakaraka") or "—") + ") are indications of a partner’s tendencies, not facts — they can also be wrong.")}</p>')
    from .appendix import render_match as _render_match
    mar.append(_render_match(lg, tech))
    mar.append(f'<p class="lb-d">{P("रिश्ते केवल विवाह नहीं होते। मित्रता, परिवार और वह ढंग जिससे आप समझौता करते हैं, इसी अध्याय के अंग हैं। परिवार में तनाव हो तो दोष देने से पहले एक शांत बातचीत का समय चुनें।", "Relationships are not only marriage. Friendship, family, and the way you make peace belong to this chapter too. If there is tension at home, choose a calm moment to talk before you assign blame.")}</p></div>')
    mar.append(_guidance(
        lg,
        ["जो बात बार-बार उलझती है, उसे एक शांत दिन पर, आरोप के बिना कहें।", "साथ बिताया छोटा, नियमित समय, कभी-कभार के बड़े उपहार से अधिक सँभालता है।"],
        ["Name the thing that keeps getting stuck, on a calm day, without accusation.", "A little regular time together steadies a bond more than an occasional large gift."],
        ["गर्म चर्चा में बड़े फैसले — अलग होना, परिवार से कट जाना, या जल्दबाजी में वादा।", "दूसरे के मौन को हमेशा अपमान न मानना।"],
        ["Large decisions made in a hot discussion — leaving, cutting off family, or a promise made in haste.", "Taking the other person’s silence as an insult every time."],
        REMEDY_HI["Venus"], REMEDY_EN["Venus"],
        chapter="marriage",
    ))
    if _cur_age_auth < 18:
        mar.insert(0, f'<p class="note">{P(f"चूँकि वर्तमान आयु लगभग {int(_cur_age_auth)} वर्ष है, इस अध्याय को वयस्क जीवन के दीर्घकालिक स्वभाव के रूप में पढ़ें।", f"Because the current age is about {int(_cur_age_auth)}, read this chapter as long-term adult relationship tendencies rather than near-term events.")}</p>')
    mar.insert(-1, partner_match_block((tech or {}).get("match"), P, T))
    smar = S("marriage", "7", "प्रेम, विवाह और रिश्ते", "Love, marriage and relationships", "".join(mar))

    fam_b = [f'<div class="prose"><p>{P("यह अध्याय माता-पिता, भाई-बहन और संतान के समय को छूता है। जहाँ आपने अपने परिवार के बारे में बताया है, उसका सम्मान किया गया है।", "This chapter touches on parents, siblings and children. Where you have told us about your family, that is respected.")}</p></div>']
    sp = (tech or {}).get("spouse") or {}
    if sp:
        fam_b.append(f'<p class="lb-d">{P("पाँचवें स्वामी " + lg.pl(sp["lord5"]) + " और पुत्रकारक " + lg.pl(sp.get("putrakaraka") or "—") + " संतान के संकेत हैं, वचन नहीं — ये ग़लत भी हो सकते हैं।", "The 5th lord (" + lg.pl(sp["lord5"]) + ") and Putrakaraka (" + lg.pl(sp.get("putrakaraka") or "—") + ") are indications about children, not a promise — they can also be wrong.")}</p>')
    kids = (life or {}).get("children")
    if kids == 0:
        fam_b.append(f'<p>{P("आपने संतान नहीं बताई। आगे के समय को परिवार और, यदि आप योजना बना रहे हों, संतान के प्रश्न के रूप में पढ़ें; दबाव के रूप में नहीं।", "You reported no children. Read the times ahead as family-focused, and as a question of children only if you are considering that — not as pressure.")}</p>')
    elif kids:
        fam_b.append(f'<p>{P("आपकी संतान है। आगे का लेख उनके साथ के समय, और केवल तभी दूसरे बच्चे की योजना, के बारे में है।", "You have children. What follows is about time with them, and about planning another child only if that is already your wish.")}</p>')
    fam_b.append(_wins_prose("child", allw.get("child") or []))
    for fk, label_hi, label_en in (("father", "पिता या पितृ-पक्ष", "Father or the paternal side"),
                                   ("mother", "माता या मातृ-पक्ष", "Mother or the maternal side"),
                                   ("siblings", "भाई-बहन", "Brothers and sisters")):
        ws = (fam or {}).get(fk) or []
        if not ws:
            continue
        bits = [P(f'{lg.ym(w["start"])}–{lg.ym(w["end"])}: {label_hi} पर ध्यान का समय, {_tone_hi(_tone_of(w))}।',
                  f'{lg.ym(w["start"])}–{lg.ym(w["end"])}: a period of attention on {label_en.lower()}, {_tone_en(_tone_of(w))}.')
                for w in ws[:3]]
        fam_b.append(f'<h3 class="s lb-d">{T(label_hi, label_en)}</h3><p class="lb-d">' + " ".join(bits) + "</p>")
    fam_b.append(f'<p class="lb-d">{P("परिवार का संघर्ष अक्सर अनकही अपेक्षा से बढ़ता है। एक साफ, कोमल सीमा कई घरों में उपाय का काम करती है।", "Family conflict often grows from an expectation that was never spoken. A clear, kind boundary does the work of a remedy in many homes.")}</p>')
    fam_b.append(social_and_competition(cc, _cur_age_auth, P, T))
    fam_b.append(_guidance(
        lg,
        ["परिवार के बुजुर्गों के साथ छोटी, नियमित मुलाकात या बात।", "बच्चों के साथ बिना फोन का एक छोटा समय।"],
        ["A short, regular visit or call with the elders of the family.", "A little time with children, or with the child-like part of your own household, without a phone."],
        ["पुरानी शिकायत को हर त्योहार पर फिर से खोलना।", "परिवार के मामलों में तीसरे व्यक्ति को बीच में बिना सोचे बुलाना।"],
        ["Reopening an old grievance at every festival.", "Bringing a third person into a family matter without thinking it through."],
        REMEDY_HI["Jupiter"], REMEDY_EN["Jupiter"],
        chapter="family",
    ))
    sfam = S("family", "8", "संतान और परिवार", "Children and family", "".join(fam_b))

    area_l = area_l or BODY_AREA[cc.lagna]
    area_6 = area_6 or BODY_AREA[(cc.lagna + 5) % 12]
    area_en = area_l[0] if isinstance(area_l, (list, tuple)) else str(area_l)
    area_hi = area_l[1] if isinstance(area_l, (list, tuple)) else str(area_l)
    a6_en = area_6[0] if isinstance(area_6, (list, tuple)) else str(area_6)
    a6_hi = area_6[1] if isinstance(area_6, (list, tuple)) else str(area_6)
    hl = [f'<div class="prose"><p class="note">{P("यह अध्याय रोग का नाम या मृत्यु नहीं बताता। यहाँ वे समय हैं जब स्वास्थ्य पर ध्यान चाहिए, और शरीर के वे क्षेत्र जिन पर दबाव अधिक पड़ सकता है। चिंता हो तो चिकित्सक से सलाह लें।", "This chapter does not name a disease or predict death. It names periods when health needs attention, and body areas that may come under strain. If you are worried, consult a doctor.")}</p>']
    hl.append(f'<p>{P(f"सामान्य रूप से {area_hi} और {a6_hi} पर नियमित ध्यान अच्छा रहता है — थकान, नींद और भोजन की आदतें सबसे पहले।", f"In a general way, the {area_en} and the {a6_en} are worth regular care — starting with tiredness, sleep and how you eat.")}</p>')
    sixth = (tech or {}).get("sixth")
    if sixth:
        hl.append(f'<p>{P(sixth[0], sixth[1])}</p>')
    if hwins:
        spans = "; ".join(f'{lg.ym(w["start"])}–{lg.ym(w["end"])}' for w in hwins[:5])
        hl.append(f'<p>{P("इन अवधियों में स्वास्थ्य पर ध्यान चाहिए: " + spans + "। इन दिनों बोझ कम करें, और यदि कुछ गलत लगे तो चिकित्सक से मिलें।", "Periods that ask for more care of your health: " + spans + ". In those months, reduce the load, and if something feels wrong, consult a doctor.")}</p>')
    if (life or {}).get("health") in ("ongoing", "past_major"):
        hl.append(f'<p>{P("आपने स्वास्थ्य का उल्लेख किया है। ज्योतिष चिकित्सा का विकल्प नहीं है; इसे केवल यह याद दिलाने दें कि विश्राम और जाँच भी कर्तव्य हैं।", "You have mentioned your health. Astrology is not a substitute for medicine; let this only remind you that rest and check-ups are also a duty.")}</p>')
    if sade_on:
        hl.append(f'<p class="lb-d">{P("शनि के इस मौसम में कई लोग अधिक थकान महसूस करते हैं। यह संकेत है कि शरीर से कम, नियमितता से अधिक काम लें।", "In this Saturn season many people feel more tired than usual. That is a sign to ask less of the body, and more of a regular routine.")}</p>')
    hl.append("</div>")
    hl.append(_guidance(
        lg,
        ["नींद और भोजन को पहले ठीक करें; नया कठिन अभ्यास बाद में।", "जो जाँच चिकित्सक ने सुझाई हो, उसे टालें नहीं।"],
        ["Put sleep and food right first; a new hard regimen can wait.", "Do not postpone a check-up your doctor has already suggested."],
        ["इंटरनेट पर लक्षण खोजकर स्वयं निदान करना।", "थकान को कमजोरी मानकर और अधिक काम लेना।"],
        ["Diagnosing yourself from a search for symptoms.", "Treating tiredness as weakness and asking still more of yourself."],
        REMEDY_HI["Moon"], REMEDY_EN["Moon"],
        chapter="health",
    ))
    hl.insert(-1, mind_and_routine(cc, P, T))
    shl = S("health", "9", "स्वास्थ्य और सुकून", "Health and wellbeing", "".join(hl))

    hom = ['<div class="prose">']
    kp_p = _kp_phrase(lg, kp, "property")
    if kp_p:
        hom.append(f"<p>{kp_p}</p>")
    hom.append(_wins_prose("property", allw.get("property") or []))
    hom.append(f'<p class="lb-d">{P("घर केवल संपत्ति नहीं, मन का ठिकाना भी है। एक कमरे को साफ और शांत रखना भी इस अध्याय की सेवा है।", "A home is not only property; it is also where the mind comes to rest. Keeping one room clean and quiet is also a way of serving this chapter.")}</p></div>')
    hom.append(_guidance(
        lg,
        ["बड़ी खरीद से पहले कागज, बजट और एक भरोसेमंद सलाह लें।", "अनुकूल महीनों में देखने और पूछने का काम आगे बढ़ाएँ, जल्दबाजी में सौदा नहीं।"],
        ["Before a large purchase, take time over the papers, the budget, and one trusted opinion.", "In a favourable month, move the looking and the asking forward — not a rushed deal."],
        ["बिना आरक्षित धन के बड़ा ऋण।", "परिवार की सहमति के बिना स्थायी फैसला।"],
        ["A large loan without a reserve.", "A lasting decision made without the agreement of the people who will live with it."],
        REMEDY_HI["Mars"], REMEDY_EN["Mars"],
        chapter="home",
    ))
    shom = S("home", "10", "घर और संपत्ति", "Home and property", "".join(hom))

    tr = ['<div class="prose">']
    kp_t = _kp_phrase(lg, kp, "move")
    if kp_t:
        tr.append(f"<p>{kp_t}</p>")
    tr.append(_wins_prose("move", allw.get("move") or []))
    if cc.house("Rahu") in (3, 9, 12) or cc.house("Saturn") == 12:
        tr.append(f'<p class="lb-d">{P("कुंडली में विदेश या दूर स्थान का विषय आसानी से उठता है। यह वादा नहीं, एक संभावना है — पढ़ाई, काम, या परिवार के कारण।", "The theme of a foreign or distant place comes up readily in this chart. That is a possibility, not a promise — through study, work, or family.")}</p>')
    tr.append("</div>")
    tr.append(_guidance(
        lg,
        ["कागज, भाषा और बचत को यात्रा से पहले शांत भाव से तैयार करें।", "नए स्थान पर एक नियमित दिनचर्या जल्दी बनाएँ।"],
        ["Prepare papers, language and savings calmly before a move.", "On a new shore, make a simple daily routine early."],
        ["बिना सोचे सब कुछ पीछे छोड़ देना।", "घर की याद में वर्तमान अवसर को न देखना।"],
        ["Leaving everything behind in a rush.", "Missing a present opportunity because of homesickness alone."],
        REMEDY_HI["Rahu"], REMEDY_EN["Rahu"],
        chapter="travel",
    ))
    strv = S("travel", "11", "यात्रा और विदेश", "Travel and life abroad", "".join(tr))

    pe = [f'<div class="prose"><p>{P("आज लोग कुंडली से केवल विवाह या नौकरी नहीं पूछते; वे यह भी पूछते हैं कि मन कैसे शांत रहे। यह अध्याय उसी के लिए है।", "People today do not only ask a chart about marriage or work; they also ask how the mind may stay at peace. This chapter is for that.")}</p>']
    _ad_hi = PLANET_HI.get(ad, '')
    _ad_en = PLANET_EN.get(ad, '')
    pe.append('<p>' + P(f"इस समय का भीतरी स्वर {_ad_hi} है। जब मन व्यग्र हो, बड़ी योजना से अधिक छोटा नियमित अभ्यास काम आता है।", f"The inner tone of this period is {_ad_en}. When the mind is restless, a small regular practice helps more than a grand plan.") + '</p>')
    if sade_on:
        pe.append(f'<p>{P("शनि के इस मौसम में अकेलापन या भारीपन असामान्य नहीं। इसे अपने चरित्र का दोष न मानें। बात करें, विश्राम करें, और यदि उदासी ठहर जाए तो किसी योग्य सलाहकार या चिकित्सक से मिलें।", "Loneliness or heaviness is not unusual in this Saturn season. Do not treat it as a fault in your character. Talk, rest, and if sadness stays, please see a qualified counsellor or a doctor.")}</p>')
    pe.append(f'<p class="lb-d">{P("आध्यात्मिक वृद्धि यहाँ किसी पंथ की माँग नहीं। यह केवल यह पूछना है: दिन के अंत में क्या शेष रहा जो सच में आपका है?", "Spiritual growth here is not a demand that you join a path. It is only the question: at the end of the day, what remains that is truly yours?")}</p></div>')
    pe.append(_guidance(
        lg,
        ["दिन में दस शांत मिनट — बिना फोन के।", "सप्ताह में एक काम केवल सेवा के लिए, फल की चिंता बिना।"],
        ["Ten quiet minutes in the day, without a phone.", "Once a week, one act done only as service, without worrying about the result."],
        ["देर रात समाचार या तुलना में मन खोना।", "कठिन भावना को केवल इच्छाशक्ति से दबाना।"],
        ["Losing the evening to late news or comparison.", "Trying to crush a difficult feeling by willpower alone."],
        REMEDY_HI["Ketu"], REMEDY_EN["Ketu"],
        chapter="peace",
    ))
    speace = S("peace", "12", "भीतरी शांति और आध्यात्मिक वृद्धि", "Inner peace and spiritual growth", "".join(pe))

    cur_age_v7 = max(0.0, (now - birth).days / 365.25)
    mu = [f'<div class="prose"><p>{P("ये आने वाले अनुकूल महीने हैं, देखने और तैयारी शुरू करने के लिए — किसी एक शुभ क्षण की चुनावी तारीख नहीं, और कोई गारंटी नहीं।", "These are favourable months ahead, for beginning to look and to prepare — not picking one single lucky minute, and not a guarantee.")}</p></div>']
    if cur_age_v7 < 18:
        mu.append(f'<p class="note">{P(f"चूँकि वर्तमान आयु लगभग {int(cur_age_v7)} वर्ष है, इसलिए विवाह, व्यापार या संपत्ति खरीद जैसी वयस्क खिड़कियाँ यहाँ नहीं दिखाई गई हैं। इसके बजाय नीचे पढ़ाई, एकाग्रता और नई आदतों के लिए सहायक महीने दिए गए हैं।", f"Because the current age is about {int(cur_age_v7)}, adult timing windows such as marriage, business ventures, and property purchases are omitted here. Below are supportive months for study, focus, and building habits.")}</p>')
        good_m = [m for m in ((ythis or {}).get("months") or []) if m.get("grade") in ("strong", "good") and m.get("start") and m["start"] >= now]
        if good_m:
            dates = ", ".join(lg.ym(m["start"]) for m in good_m[:5])
            mu.append(f'<h3 class="s">{T("पढ़ाई, सीखना और नियमित अभ्यास", "Study, learning and steady routines")}</h3><p>{P(f"देखने लायक महीने: {dates}।", f"Supportive months to lean into: {dates}.")}</p>')
        else:
            mu.append(f'<p>{P("इस वर्ष के सभी महीने नियमित पढ़ाई और शांत दिनचर्या के लिए सामान्य रूप से अनुकूल हैं।", "The months ahead support steady everyday study and calm routines without needing special dates.")}</p>')
    else:
        labels = {"marriage": ("विवाह या रिश्ता", "Marriage or a relationship"),
                  "property": ("घर या संपत्ति", "A home or property"),
                  "business": ("व्यापार या नया काम", "Business or a new venture")}
        for key, (thi, ten) in labels.items():
            months = (muh or {}).get(key) or []
            if not months:
                mu.append(f'<p>{P(f"{thi} के लिए अगले डेढ़ वर्ष में कोई स्पष्ट रूप से उभरा महीना नहीं दिखता; इसका अर्थ यह नहीं कि काम न करें, केवल यह कि और सबूत लेकर चलें।", f"For {ten.lower()}, no month stands out clearly in the next year and a half. That does not mean you should not act; it means you should walk with more evidence.")}</p>')
                continue
            dates = ", ".join(lg.ym(m["start"]) for m in months[:5])
            mu.append(f'<h3 class="s">{T(thi, ten)}</h3><p>{P(f"देखने लायक महीने: {dates}।", f"Months worth looking at: {dates}.")}</p>')
    mu.append(_guidance(
        lg,
        ["अनुकूल महीने में कागज और बातचीत आगे बढ़ाएँ।", "परिवार या साथी को समय से बताएँ, अंतिम दिन नहीं।"],
        ["In a favourable month, move the papers and the conversations forward.", "Tell family or a partner in good time, not on the last day."],
        ["केवल महीने के नाम पर बिना तैयारी के हस्ताक्षर।", "एक महीने को चूक कर यह मान लेना कि अवसर गया।"],
        ["Signing without preparation, only because the month is named here.", "Treating a missed month as the end of the chance."],
        REMEDY_HI["Jupiter"], REMEDY_EN["Jupiter"],
        chapter="timing",
    ))
    mu.insert(0, pratyantar_and_sky_block(tech, lg, P, T))
    smu = S("timing", "13", "आगे के अनुकूल महीने", "Favourable months ahead", "".join(mu))

    rb = [f'<div class="prose"><p>{P("ये अभ्यास सस्ते और पारंपरिक हैं। ये चिकित्सा, कानूनी या आर्थिक सलाह नहीं हैं, और न ही रत्न बेचने का प्रस्ताव। इन्हें अपनाएँ यदि ये आपको शांत करें; कोई डर नहीं, कोई गारंटी नहीं।", "These practices are inexpensive and traditional. They are not medical, legal or financial advice, and they are not a push to buy gems. Take them up if they steady you; there is no fear here, and no guarantee.")}</p></div>']
    for i, (kind, planet) in enumerate((rems or [])[:3], 1):
        rb.append(f'<h3 class="s">{T("अभ्यास " + str(i), "Practice " + str(i))} · {lg.pl(planet)}</h3>'
                  f'<p>{P(REMEDY_HI.get(planet, REMEDY_HI["Jupiter"]), REMEDY_EN.get(planet, REMEDY_EN["Jupiter"]))}</p>')
    rb.append(f'<h3 class="s">{T("परंपरागत संकेत (वैकल्पिक)", "Optional traditional cues")}</h3>'
              f'<p class="lb-d">{P("नीचे के संकेत सांस्कृतिक परंपरा हैं और ऊपर के समय-विश्लेषण का हिस्सा नहीं हैं। इन्हें केवल रुचि के लिए पढ़ें।", "The cues below are cultural tradition and are not part of the timing analysis above. Read them for interest only.")}</p>'
              + lucky_strip(cc, P, T) + numerology_card(birth, P, T))
    rb.append(ics_btn)
    srem = S("remedies", "14", "सादे अभ्यास", "Simple practices", "".join(rb))

    ticks = []
    seen = set()
    def add_tick(kd, year, month, checked=False):
        keyt = (kd, year, month or 0)
        if keyt in seen or not kd or not year:
            return
        seen.add(keyt)
        ch = " checked" if checked else ""
        mon = month or ""
        label = P(f"{year} के आसपास {KIND_HI.get(kd, kd)} — यह मेरे जीवन से मिला",
                  f"Around {year}, {KIND_EN.get(kd, kd)} — this matched my life")
        ticks.append(f'<label><input type="checkbox" class="v7tick" data-kind="{kd}" data-year="{year}" data-month="{mon}"{ch}> {label}</label>')
    # stored ticks first, so a saved match stays visible and checked
    for m in (feedback or []):
        if m.get("kind") and m.get("year"):
            add_tick(m["kind"], int(m["year"]), m.get("month"), checked=True)
    # events the reader entered
    for e in (events or []):
        if e.get("kind") and e.get("year") and e["year"] < now.year:
            already = any(m.get("kind") == e["kind"] and int(m.get("year") or 0) == int(e["year"]) for m in (feedback or []))
            add_tick(e["kind"], int(e["year"]), e.get("month"), checked=already)
    extra_ws = list(allw.items()) + [(k, (fam or {}).get(k) or []) for k in (fam or {})] + [("income", inc or []), ("lean", lean or [])]
    for kd, ws in extra_ws:
        for w in ws:
            if not w.get("past"):
                continue
            already = any(m.get("kind") == kd and int(m.get("year") or 0) == w["start"].year for m in (feedback or []))
            add_tick(kd, w["start"].year, w["start"].month, checked=already)
    if not ticks:
        ticks.append(f'<p>{P("जब पिछले अध्याय आपके जीवन से मेल खाएँ, बाद में यहाँ चिह्न लगा सकेंगे।", "When a past chapter matches your life, you will be able to tick it here later.")}</p>')
    fb = (
        f'<div class="fb"><p>{P("जो बीती बातें आपके जीवन से मिलाएँ, उन्हें चुनें। इससे पुस्तक जन्म-समय की जाँच फिर देख सकती है। आपके चिह्न केवल आपकी कुंजी से जुड़े रहते हैं, नाम या जन्म-विवरण के साथ नहीं, और कुंजी समाप्त होने पर मिट जाते हैं।", "Tick the past things that matched your life. The book can then look again at the birth-time check. Your ticks stay only with your unlock token, not with your name or birth details, and they lapse when the token does.")}</p>'
        + "".join(ticks[:20])
        + f'<p><button type="button" class="icsbtn" data-kv3="feedback">{T("चयन सहेजें और पुस्तक फिर बनाएँ", "Save these ticks and rebuild the book")}</button></p></div>'
    )
    sfb = S("feedback", "15", "क्या सच लगा", "What felt true", fb)

    meth = (
        f'<div class="prose"><p>{P("यह एक नियम-आधारित, कंप्यूटर से बनी जीवन-पुस्तक है, व्यक्तिगत परामर्श नहीं। गणना स्विस एफेमेरिस से होती है; पूर्व-निर्धारित अयनांश लाहिरी, नोड मध्यम, और वर्ष 365.25 दिन का है — इन्हें फ़ॉर्म के उन्नत विकल्पों में बदला जा सकता है। भाव पूर्ण-राशि हैं। कहानी के अध्याय गद्य में हैं; तकनीकी तालिकाएँ परिशिष्ट में हैं।", "This is a rule-based, computer-generated life book, not a personal consultation. Charts are calculated with Swiss Ephemeris; the defaults are Lahiri ayanamsa, the mean node, and a 365.25-day year — these can be changed in the form’s advanced options. Houses are whole-sign. The story chapters are prose; the technical tables live in the appendix.")}</p>'

        f'<p>{P("कुंडली दैव की प्रवृत्तियाँ बताती है, जिन्हें पुरुषार्थ — आपके प्रयास, चुनाव और आदत — आकार देते हैं। यह भाग्य की मोहर नहीं है।", "The chart describes tendencies of fate (daiva) that are shaped by effort (purushakara) — your work, your choices and your habits. It is not a seal of fate.")}</p>'
        f'<p class="lb-d">{P("1985 में Nature पत्रिका में छपे कार्लसन के एक सुप्रसिद्ध अध्ययन में ज्योतिषियों का एक समूह व्यक्तित्व-रूपरेखा से कुंडली मिलाने में संयोग से बेहतर नहीं रहा। हम इसका उल्लेख इसलिए करते हैं कि यह पुस्तक मार्गदर्शन की तरह पढ़ी जाए, प्रमाण की तरह नहीं।", "A well-known 1985 study in Nature (Carlson) found that a group of astrologers did no better than chance at matching charts to personality profiles. We mention this so the book is read as a guide, not as proof.")}</p>'
        f'<p class="lb-d">{P("जन्म-समय की जाँच, यदि की गई, लगभग ±2 घंटे के दायरे में होती है और आपकी तारीखों के भरोसे पर भार देती है। एक गलत तारीख परिणाम हिला सकती है। वर्षेश्वर पाँच अधिकारियों में से पंचवर्गीय बल से चुना जाता है। स्वास्थ्य पर रोग या मृत्यु का दावा नहीं किया जाता। काल सर्प जैसे योग शास्त्र में विवादित हैं; यह पुस्तक उन्हें शाप या सशुल्क उपाय का विषय नहीं बनाती। उपाय और अनुकूल महीने मार्गदर्शन हैं, गारंटी नहीं।", "The birth-time check, when it is done, searches about ±2 hours and gives more weight to dates you were sure of. A wrong date can move the result. The yearly helper planet is chosen using a standard traditional strength score. There are no claims of disease or death. Yogas such as Kaal Sarp are disputed classically; this book does not treat them as a curse or sell a paid remedy. Practices and favourable months are guidance, not a guarantee.")}</p>'
        f'<p>{P("महत्वपूर्ण निर्णयों के लिए किसी योग्य ज्योतिषी और, जहाँ चाहिए, चिकित्सक, कानूनी या आर्थिक सलाहकार से परामर्श अवश्य लें।", "For important life decisions, please consult a qualified astrologer and, where needed, a doctor, a lawyer or a financial adviser.")}</p>'
        f"<p><b>{P('अस्वीकरण', 'Disclaimer')}:</b> {P('यह रिपोर्ट केवल मनोरंजन और सामान्य जानकारी के उद्देश्य से है। यह कंप्यूटर द्वारा निर्मित पारंपरिक सामग्री है, चिकित्सा, कानूनी या आर्थिक सलाह नहीं। किसी भी निर्णय या परिणाम के लिए हम किसी भी तरह ज़िम्मेदार नहीं ठहराए जा सकते; कृपया अपने विवेक से ख़रीदें और उपयोग करें।', 'For entertainment and informational purposes only. This is a computer-generated traditional report and is not medical, legal, financial, or psychological advice. We cannot be held responsible in any way for any decisions, actions, or outcomes; please buy and use at your own discretion.')}</p>"
        f"<p>© KundaliV3</p></div>"
    )
    smeth = S("method", "18", "यह पुस्तक कैसे बनी", "How this book was written", meth)
    from .appendix import render_appendix, render_verify
    sapp = S("appendix", "17", "परिशिष्ट: तालिकाएँ", "Appendix: tables",
             render_appendix(lg, tech, now, birth, ythis, L))
    sver = S("verify", "16", "बीते वर्षों की जाँच", "A check of past years",
             render_verify(lg, allw, (tech or {}).get("failed") or [], now))

    toc_v7 = toc_block(T)
    body = (cover + glance + janma + bar + toc_v7 + ssum + syou + spast + spres + shard + sfut
            + scar + smar + sfam + shl + shom + strv + speace + smu + srem + sfb + sver + sapp + smeth)
    data = {"name": nm_en, "years": [int(y["start"].year) for y in y_next]}
    data_tag = f'<div id="v7data">{_x(json.dumps(data, ensure_ascii=False))}</div>'
    title = T(f"{nm_hi} · जीवन-पुस्तक (V7)", f"{nm_en} · Life Book (V7)")
    html = (
        f'<!doctype html><html lang="{"en" if (L == "en" or _is_hl) else "hi"}" class="lb-brief"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{_x(title)}</title>'
        '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;600;700&family=Noto+Sans+Devanagari:wght@400;600;700&family=Noto+Serif:wght@400;700&family=Noto+Serif+Devanagari:wght@400;700&display=swap" rel="stylesheet">'
        f"<style>{BOOK_CSS}</style></head><body>{body}{data_tag}"
        f"<script>{SCRIPT}</script></body></html>"
    )
    # someone who is already married (questionnaire or an entered marriage event) is not waiting for "a marriage"
    try:
        from .tech import infer_life
        if infer_life(life, events).get("marital") == "married":
            html = html.replace(KIND_EN["marriage"], "your marriage or partner").replace(KIND_HI["marriage"], "आपका वैवाहिक जीवन या जीवनसाथी")
    except Exception:
        pass
    return hi_to_hinglish(html) if _is_hl else html
