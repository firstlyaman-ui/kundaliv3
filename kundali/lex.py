"""Bilingual vocabulary shared by the interpretation engine (hi, en)."""
from .engine import SIGNS_HI, NAK_HI, NAK, PL_HI, PL
SIGN_EN=['Aries','Taurus','Gemini','Cancer','Leo','Virgo','Libra','Scorpio','Sagittarius','Capricorn','Aquarius','Pisces']
NAK_EN=NAK
PL_EN={p:p for p in PL}; PL_EN['Asc']='Ascendant'
ORD_HI=['प्रथम','द्वितीय','तृतीय','चतुर्थ','पंचम','षष्ठ','सप्तम','अष्टम','नवम','दशम','एकादश','द्वादश']
ORD_EN=['1st','2nd','3rd','4th','5th','6th','7th','8th','9th','10th','11th','12th']
LORDN_HI=['लग्नेश','धनेश','तृतीयेश','चतुर्थेश','पंचमेश','षष्ठेश','सप्तमेश','अष्टमेश','नवमेश','दशमेश','एकादशेश','द्वादशेश']
LORDN_EN=['lagna lord','2nd lord','3rd lord','4th lord','5th lord','6th lord','7th lord','8th lord','9th lord','10th lord','11th lord','12th lord']
HOUSE_AREA=[('शरीर, स्वभाव एवं व्यक्तित्व','body, temperament and personality'),('धन, वाणी एवं कुटुंब','wealth, speech and family'),
 ('साहस, पराक्रम एवं भाई-बहन','courage, effort and siblings'),('माता, घर, वाहन एवं मन की शांति','mother, home, vehicles and peace of mind'),
 ('बुद्धि, विद्या एवं संतान','intellect, learning and children'),('प्रतिस्पर्धा, ऋण, रोग एवं सेवा','competition, debts, health issues and service'),
 ('जीवनसाथी, साझेदारी एवं सार्वजनिक संबंध','spouse, partnerships and public dealings'),('अचानक बदलाव, शोध एवं गुप्त विषय','sudden changes, research and hidden matters'),
 ('भाग्य, पिता, धर्म एवं गुरु','fortune, father, dharma and teachers'),('कार्य, पद एवं प्रतिष्ठा','career, position and reputation'),
 ('आय, लाभ, मित्र एवं इच्छापूर्ति','income, gains, friends and fulfilment of wishes'),('ख़र्च, विदेश, नींद एवं मोक्ष','expenses, foreign lands, sleep and liberation')]
HOUSE_SHORT=[('व्यक्तित्व','self'),('धन','wealth'),('पराक्रम','courage'),('घर-सुख','home'),('बुद्धि-संतान','intellect & children'),('प्रतिस्पर्धा','competition'),
 ('साझेदारी','partnership'),('बदलाव','transformation'),('भाग्य','fortune'),('कार्य','career'),('लाभ','gains'),('व्यय-विदेश','expenses & abroad')]
DIG_EN={'exalted':'exalted','debilitated':'debilitated','moolatrikona':'moolatrikona','own':'own sign','great friend':'great friend','friend':'friendly','neutral':'neutral','enemy':'enemy sign','great enemy':'great enemy'}
DIG_HI={'exalted':'उच्च','debilitated':'नीच','moolatrikona':'मूलत्रिकोण','own':'स्वराशि','great friend':'अतिमित्र','friend':'मित्र','neutral':'सम','enemy':'शत्रु','great enemy':'अतिशत्रु'}
MON_EN=['January','February','March','April','May','June','July','August','September','October','November','December']
MON_HI=['जनवरी','फ़रवरी','मार्च','अप्रैल','मई','जून','जुलाई','अगस्त','सितंबर','अक्टूबर','नवंबर','दिसंबर']
def sign(i,L): return SIGNS_HI[i] if L=='hi' else SIGN_EN[i]
def pl(p,L): return PL_HI[p] if L=='hi' else PL_EN[p]
def nak(i,L): return NAK_HI[i] if L=='hi' else NAK_EN[i]
def ordh(h,L): return ORD_HI[h-1] if L=='hi' else ORD_EN[h-1]
def lordn(h,L): return LORDN_HI[h-1] if L=='hi' else LORDN_EN[h-1]
def area(h,L): return HOUSE_AREA[h-1][0 if L=='hi' else 1]
def short(h,L): return HOUSE_SHORT[h-1][0 if L=='hi' else 1]
def dig(d,L): return DIG_HI[d] if L=='hi' else DIG_EN[d]
def dlong(d,L): return f"{d.day} {MON_HI[d.month-1]} {d.year}" if L=='hi' else f"{d.day} {MON_EN[d.month-1]} {d.year}"
def dmy(d): return d.strftime('%d-%m-%Y')
def my(d,L): return f"{MON_HI[d.month-1]} {d.year}" if L=='hi' else f"{MON_EN[d.month-1]} {d.year}"
def house_word(h,L): return f"{ORD_HI[h-1]} भाव" if L=='hi' else f"{ORD_EN[h-1]} house"
def join(items,L):
    items=[x for x in items if x]
    if not items: return ''
    if len(items)==1: return items[0]
    return (', '.join(items[:-1])+(' एवं ' if L=='hi' else ' and ')+items[-1])
