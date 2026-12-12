"""Fixed, bilingual lookups for the web tools and local MCP reader. No clock or network."""
from typing import get_args
from .snapshot import Star, Sign, boundary_distance

# In nakshatra order, four padas per row. Checked against Chart.avakahada for all 108.
# Each entry gives the exact sound in two scripts and two curated examples.
# For rare initials the examples use an explicitly identified alternative instead.
_NAMES = """
चू Choo चूड़ामणि Chudamani चूड़ाला Chudala | चे Che चेतन Chetan चेतना Chetna | चो Cho चोलराज Cholaraj चोला Chola | ला La लावण्या Lavanya लालित्य Lalitya
ली Lee लीला Leela लीशान Leeshan | लू Loo लूना Luna लूकस Lucas | ले Le लेखा Lekha लेखित Lekhit | लो Lo लोकेश Lokesh लोपामुद्रा Lopamudra
अ A अनय Anay अनिका Anika | ई Ee ईशान Ishaan ईशा Isha | उ U उदय Uday उमा Uma | ए E एकता Ekta एकांश Ekansh
ओ O ओम Om ओजस्वी Ojasvi | वा Va वाणी Vani वामन Vaman | वी Vee वीर Veer वीणा Veena | वू Voo वाणी Vani वासु Vasu
वे Ve वेद Ved वेदिका Vedika | वो Vo वंश Vansh वंदना Vandana | का Ka काव्या Kavya कार्तिक Kartik | की Kee कीर्ति Kirti कीर्तन Kirtan
कु Ku कुशल Kushal कुमुद Kumud | घ Gha घनश्याम Ghanshyam घनश्री Ghanashree | ङ Nga नमन Naman नलिनी Nalini | छ Chha छवि Chhavi छाया Chhaya
के Ke केशव Keshav केतकी Ketaki | को Ko कोमल Komal कोविद Kovid | हा Ha हार्दिक Hardik हारिका Harika | ही Hee हीरा Heera हीना Heena
हु Hu हुमा Huma हुसैन Hussain | हे He हेमंत Hemant हेमा Hema | हो Ho होमेश Homesh होमिका Homika | डा Da डाली Dali डारिया Daria
डी Dee डीना Dina डीन Dean | डू Doo दुर्गा Durga दुष्यंत Dushyant | डे De डेविड David डेज़ी Daisy | डो Do डोली Doli डोरियन Dorian
मा Ma मानसी Mansi माधव Madhav | मी Mee मीरा Meera मीत Meet | मू Moo मूलचंद Moolchand मूर्ति Murti | मे Me मेघा Megha मेहुल Mehul
मो Mo मोहन Mohan मोनिका Monika | टा Ta तान्या Tanya तारा Tara | टी Tee टीना Tina टीया Tiya | टू Too तुषार Tushar तुलसी Tulsi
टे Te टेसा Tessa टेड Ted | टो To टोनी Tony टोशा Tosha | पा Pa पार्थ Parth पायल Payal | पी Pee पीयूष Piyush पीहू Pihu
पू Poo पूजा Puja पूरव Purav | ष Sha षण्मुख Shanmukh षष्ठी Shashthi | ण Na नीरव Nirav नंदिनी Nandini | ठ Tha तन्वी Tanvi तनय Tanay
पे Pe पेम्बा Pemba पेमा Pema | पो Po पोषण Poshan पोषिता Poshita | रा Ra राघव Raghav राधा Radha | री Ree रीना Reena रीत Reet
रू Roo रूप Rup रूही Ruhi | रे Re रेवा Reva रेयांश Reyansh | रो Ro रोहन Rohan रोशनी Roshni | ता Ta तारा Tara तारक Tarak
ती Tee तीर्थ Tirth तीस्ता Teesta | तू Too तूलिका Tulika तूर्य Turya | ते Te तेजस Tejas तेजस्वी Tejasvi | तो To तोषित Toshit तोरल Toral
ना Na नारायण Narayan नाव्या Navya | नी Nee नील Neel नीरजा Neerja | नू Noo नूर Noor नूपुर Nupur | ने Ne नेहा Neha नेहल Nehal
नो No नोरा Nora नोएल Noel | या Ya यामिनी Yamini याशिका Yashika | यी Yee यश Yash यति Yati | यू Yoo यूसुफ Yusuf यूतिका Yuthika
ये Ye येशु Yeshu येना Yena | यो Yo योगेश Yogesh योगिता Yogita | भा Bha भाव्या Bhavya भानु Bhanu | भी Bhee भीम Bhim भीष्म Bhishma
भू Bhoo भूमि Bhumi भूषण Bhushan | धा Dha धारिणी Dharini धार्मिक Dharmik | फा Pha फाल्गुन Phalgun फाल्गुनी Phalguni | ढा Dha धारा Dhara धान्या Dhanya
भे Bhe भैरव Bhairav भैरवी Bhairavi | भो Bho भोला Bhola भोलेश Bholesh | जा Ja जानकी Janaki जागृत Jagrit | जी Jee जीवन Jeevan जीविका Jeevika
खी Khee ख्याति Khyati खुशाल Khushal | खू Khoo खुशी Khushi खुशबू Khushboo | खे Khe खेमा Khema खेमचंद Khemchand | खो Kho खुशी Khushi खुशाल Khushal
गा Ga गायत्री Gayatri गार्गी Gargi | गी Gee गीत Geet गीता Geeta | गू Goo गुणित Gunit गुंजन Gunjan | गे Ge गेहन Gehan गेया Geya
गो Go गोपाल Gopal गोविंद Govind | सा Sa सार्थक Sarthak सान्वी Saanvi | सी See सीता Sita सीमा Seema | सू Soo सूर्य Surya सूरी Suri
से Se सेजल Sejal सेतु Setu | सो So सोहम Soham सोनल Sonal | दा Da दामिनी Damini दानिश Danish | दी Dee दीपक Deepak दीया Diya
दू Doo दूर्वा Durva दूतिका Dutika | थ Tha थरुण Tharun थिया Thiya | झ Jha झलक Jhalak झरना Jharna | ञ Nya न्याय Nyay न्यासा Nyasa
दे De देव Dev देविका Devika | दो Do दोलन Dolan दोहा Doha | चा Cha चारु Charu चाणक्य Chanakya | ची Chee चित्रा Chitra चिन्मय Chinmay
"""
_NAME_ROWS = tuple(tuple(tuple(cell.split()) for cell in line.split('|'))
                   for line in _NAMES.strip().splitlines())
_ALTERNATES = {'वू':'वा', 'वो':'व', 'ङ':'न', 'डू':'दु', 'टू':'तु', 'ण':'न', 'यी':'य',
               'ढा':'धा', 'भे':'भै', 'खी':'ख', 'खू':'खु', 'गू':'गु', 'ञ':'न्य', 'ठ':'त', 'टा':'ता', 'खो':'खु', 'ची':'चि'}


def baby_names(nakshatra, pada):
    """No random choices, gender assumptions, user identifiers or model calls."""
    if not 1 <= pada <= 4:
        raise ValueError("Unknown pada")
    sound, roman, a_hi, a, b_hi, b = _NAME_ROWS[get_args(Star).index(nakshatra)][pada-1]
    return dict(version=1, nakshatra=nakshatra, pada=pada, syllable=sound, roman=roman,
                alternative=_ALTERNATES.get(sound),
                names=[dict(en=a, hi=a_hi), dict(en=b, hi=b_hi)])


# Reviewed 2026-12-12. Keys in the first three references are signs in zodiac order.
# Only the ruler's gem was extracted from lists that also include other stones.
# The fourth source corroborates planet/stone pairs only. See docs/BIRTH_TOOLS.md.
_SIGN_SOURCES = (
    ("AstroSage", "https://www.astrosage.com/gemstones/",
     ("Red coral","Diamond","Emerald","Pearl","Ruby","Emerald","Diamond","Red coral",
      "Yellow sapphire","Blue sapphire","Blue sapphire","Yellow sapphire")),
    ("Gemstoneuniverse", "https://www.gemstoneuniverse.com/luckygemsascendant.html",
     ("Red coral","Diamond","Emerald","Pearl","Ruby","Emerald","Diamond","Red coral",
      "Yellow sapphire","Blue sapphire","Blue sapphire","Yellow sapphire")),
    ("Indastro", "https://www.indastro.com/astrology-articles/relationship-between-vedic-astrology-gemstones.html",
     ("Red coral","Diamond","Emerald","Pearl","Ruby","Emerald","Diamond","Red coral",
      "Yellow sapphire","Blue sapphire","Blue sapphire","Yellow sapphire")),
)
_NAV = ("Rudra Centre", "https://www.rudraksha-ratna.com/articles/navratna-gemstones",
        {"Mars":"Red coral", "Venus":"Diamond", "Mercury":"Emerald", "Moon":"Pearl",
         "Sun":"Ruby", "Jupiter":"Yellow sapphire", "Saturn":"Blue sapphire"})
_RULERS = ("Mars","Venus","Mercury","Moon","Sun","Mercury","Venus","Mars","Jupiter","Saturn","Saturn","Jupiter")
_HINDI = {"Red coral":"लाल मूँगा", "Diamond":"हीरा", "Emerald":"पन्ना", "Pearl":"मोती", "Ruby":"माणिक्य",
          "Yellow sapphire":"पुखराज", "Blue sapphire":"नीलम"}


def gemstone(sign, absolute_degrees):
    """Return a traditional association only if independently recorded tables agree."""
    i = get_args(Sign).index(sign)
    ruler = _RULERS[i]
    candidates = [(label, url, table[i] if i < len(table) else None)
                  for label, url, table in _SIGN_SOURCES]
    label, url, by_planet = _NAV
    candidates.append((label, url, by_planet.get(ruler)))
    evidence = [dict(publisher=k, url=u) for k, u, stone in candidates if stone]
    choices = {stone for _, _, stone in candidates if stone}
    agreed = 3 <= len({r["publisher"] for r in evidence}) <= 7 and len(choices) == 1
    gem = next(iter(choices)) if agreed else None
    return dict(version=1, lagna=sign, ruler=ruler, stone=gem, stone_hi=_HINDI.get(gem),
                near_boundary=boundary_distance(absolute_degrees)["D1"] <= 60,
                sources=evidence, reviewed="2026-12-12", method="Traditional ascendant ruler association",
                note="Symbolic only. No proven health, financial or predictive benefit. No purchase is needed.")
