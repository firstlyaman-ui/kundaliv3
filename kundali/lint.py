"""Content lints: banned words (Hindi + English) and spelling."""
import re
BANNED_SUB=["भयंकर","विनाश","मृत्यु","अरिष्ट","उन्मादी","आयु क्षय","आयु भाव","अल्पायु","दीर्घायु","चाण्डाल","चांडाल","राजदण्ड","राजदंड","सर्प-भय","निश्चित ही","अवश्य हानि","लाल किताब","टोटका","घोड़े की नाल","सवा लाख","अशुभ मास","बालारिष्ट","आयु प्रेडिक्शन","परस्त्रीगामी","मारकेश","विष-भय","जड़ी"]
BANNED_TOK=["विष","वध","यंत्र","यंत्रों","मारक","नैधन"]
SPELL_BAD=["कुण्डली","चन्द्र","अन्तर","आरम्भ","सम्बन्ध","प्रत्यन्तर","सितम्बर","अक्तूबर","नवम्बर","दिसम्बर","पण्डित","हिन्दी","सम्पूर्ण","अवकहडा","लहरी","गण्डमूल","पञ्चांग","मङ्गल","कण्टक","अन्तर्दशा","मंगली "]
SPELL_TOK=["ज्योतिषिय","ज्योतिषि"]
EN_BAD=r"\b(death|dying|fatal|curse[sd]?|cursed|doom\w*|disaster\w*|catastroph\w*|evil|poison\w*|widow\w*|kill\w*|lal kitab|totka|short[- ]lived|longevity|certainly will|definitely will|will surely)\b"
EN_GUAR=r"\bguarantee[sd]?\b"
def lint(text):
    out=[]
    for w in BANNED_SUB+SPELL_BAD:
        if w in text: out.append(('hi',w))
    toks=set(re.findall(r'[\u0900-\u097F]+',text))
    for w in BANNED_TOK+SPELL_TOK:
        if w in toks: out.append(('hi-tok',w))
    for m in set(re.findall(EN_BAD,text,re.I)): out.append(('en',m))
    for m in re.finditer(EN_GUAR,text,re.I):
        ctx=text[max(0,m.start()-40):m.start()].lower()
        if not re.search(r"\b(no|not|never|without|cannot)\b",ctx): out.append(('en','guarantee'))
    return out
