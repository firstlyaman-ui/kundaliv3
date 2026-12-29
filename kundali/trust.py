"""Calculation settings and birth-time sensitivity, shown in every report so readers can see how it was made."""
import datetime as dt
from .engine import asc_of, varga_sign, nak_of, body, swe

SIGN_EN = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo', 'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces']
SIGN_HI = ['मेष', 'वृषभ', 'मिथुन', 'कर्क', 'सिंह', 'कन्या', 'तुला', 'वृश्चिक', 'धनु', 'मकर', 'कुंभ', 'मीन']


def _keys(jd, lat, lon):
    a = asc_of(jd, lat, lon)[0]
    moon = body(jd, 'Moon')[0]
    return dict(lagna=int(a // 30), d9=varga_sign(a, 9), d10=varga_sign(a, 10), nak=nak_of(moon)[0])


# The lagna and the Moon's nakshatra are checked 5 minutes either side. The navamsa and D10 lagnas move every
# 12 to 13 minutes, so a 5-minute window would flag almost every chart; they are checked 2 minutes either side.
WINDOW = {'lagna': 5, 'nak': 5, 'd9': 2, 'd10': 2}


def boundary_note(c):
    """Flag a one-arcminute margin separately from the time uncertainty window."""
    from .snapshot import boundary_distance
    gap = boundary_distance(c.asc)
    if gap["D1"] <= 60:
        return ("लग्न राशि की सीमा से एक कला के भीतर है। जन्म के सेकंड, सटीक स्थान और अयनांश जाँचें। थोड़े से अंतर से लग्न और नवांश दोनों बदल सकते हैं।",
                "The ascendant is within one arcminute of a sign boundary. Check the recorded seconds, exact location and ayanamsa. Small differences can change both the rising sign and Navamsha.")
    if gap["D9"] <= 60:
        return ("नवांश लग्न की सीमा एक कला के भीतर है। जन्म के सेकंड, सटीक स्थान और अयनांश जाँचें।",
                "The ascendant is within one arcminute of a Navamsha boundary. Check the recorded seconds, exact location and ayanamsa before relying on D9.")


def sensitivity(c):
    """Keys among lagna, nak, d9, d10 that change within their window of the given time (empty when steady)."""
    k0 = _keys(c.jd, c.lat, c.lon)
    out = []
    for key in ('lagna', 'nak', 'd9', 'd10'):
        w = WINDOW[key]
        if any(_keys(c.jd + dm / 1440.0, c.lat, c.lon)[key] != k0[key] for dm in (-w, w)):
            out.append(key)
    return out


_NAME = {'lagna': ('लग्न', 'the rising sign (lagna)'), 'd9': ('नवांश लग्न', 'the navamsa (D9) lagna'),
         'd10': ('दशमांश (D10) लग्न', 'the career chart (D10) lagna'), 'nak': ('चंद्र नक्षत्र', 'the Moon’s nakshatra')}


def _join(xs, conj):
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + f' {conj} ' + xs[-1]


def sensitivity_text(keys):
    """(hi, en) note, or None when nothing changes."""
    if not keys:
        return None
    parts_hi, parts_en = [], []
    for w in sorted({WINDOW[k] for k in keys}, reverse=True):
        ks = [k for k in keys if WINDOW[k] == w]
        parts_hi.append(f'{_join([_NAME[k][0] for k in ks], "और")} {w} मिनट के अंतर से बदल सकता है')
        parts_en.append(f'{_join([_NAME[k][1] for k in ks], "and")} can change with a {w}-minute difference')
    hi = 'जन्म-समय पर निर्भरता: ' + '; '.join(parts_hi) + '। जन्म-समय पक्का न हो तो इनसे जुड़ी बातें कम भरोसे से पढ़ें, या जन्म-समय की जाँच कर लें।'
    en = 'How much this rests on the birth time: ' + '; '.join(parts_en) + '. If the time is not exact, read the parts that rest on these with less certainty, or check the birth time.'
    return hi, en


AYAN = {'lahiri': ('लाहिड़ी (चित्रपक्ष), सही (न्यूटेशन सहित)', 'Lahiri (Chitrapaksha), true with nutation'),
        'kp': ('कृष्णमूर्ति (KP)', 'Krishnamurti (KP)'), 'raman': ('रमन', 'Raman')}
YEAR = {'sidereal': ('सत्य नाक्षत्र वर्ष', 'True sidereal year'), 'truesid': ('सत्य नाक्षत्र वर्ष', 'True sidereal year'),
        'mean365': ('365.25 दिन का वर्ष', '365.25-day year'), '360': ('360 दिन का वर्ष', '360-day year')}


def settings_rows(c, opts=None):
    """(label_hi, label_en, value_hi, value_en) rows describing how the chart was calculated."""
    opts = opts or getattr(c, "options", None) or {}
    node = opts.get('node') or getattr(c, 'node', 'mean'); year = opts.get('year') or 'sidereal'
    ay = AYAN.get(opts.get('ayanamsa') or 'lahiri', AYAN['lahiri']); yr = YEAR.get(year, YEAR['sidereal'])
    tz = c.tz; sign = '+' if tz >= 0 else '-'
    h, remainder = divmod(round(abs(tz) * 3600), 3600)
    m, secs = divmod(remainder, 60)
    tzs = f'UTC{sign}{h}:{m:02d}' + (f':{secs:02d}' if secs else '')
    war = getattr(c, 'war_corr', None)
    # These are the actual inputs of the chart that was used, including any
    # explicitly selected rectification and historical time-zone offset.
    local = c.local.strftime('%Y-%m-%d %H:%M:%S')
    utc = (c.local - dt.timedelta(seconds=round(tz * 3600))).strftime('%Y-%m-%d %H:%M:%S UTC')
    coords = f'{abs(c.lat):.5f}° {"N" if c.lat >= 0 else "S"}, {abs(c.lon):.5f}° {"E" if c.lon >= 0 else "W"}'
    rows = [
        ('ग्रहों की गणना', 'Planetary calculation', f'Swiss Ephemeris {swe.version}', f'Swiss Ephemeris {swe.version}'),
        ('गणना में लिया जन्म-समय (वर्ष-माह-दिन)', 'Birth time used (year-month-day)', local, local),
        ('विश्व मानक समय (UTC)', 'Birth time in UTC', utc, utc),
        ('स्थान के निर्देशांक', 'Location coordinates', coords, coords),

        ('अयनांश (राशि पद्धति का स्थानांतरण)', 'Ayanamsa (sidereal zodiac offset)', ay[0] + f' · {c.ayan:.6f}°', ay[1] + f' · {c.ayan:.6f}°'),
        ('भाव पद्धति', 'House system', 'पूर्ण राशि (whole sign)', 'Whole sign'),
        ('राहु-केतु', 'Rahu and Ketu', 'मध्यम (mean) राहु' if node == 'mean' else 'सत्य (true) राहु', 'Mean node' if node == 'mean' else 'True node'),
        ('दशा वर्ष', 'Dasha year', yr[0], yr[1]),
        ('वर्षफल', 'Annual chart', 'सूर्य के ठीक जन्म-अंश पर लौटने का क्षण', 'The exact moment the Sun returns to its birth degree'),
        ('सूर्योदय', 'Sunrise', 'सूर्य-बिंब का केंद्र, अपवर्तन के बिना (हिंदू वार और इष्टकाल के लिए)', 'Centre of the Sun’s disc, without refraction (for the Hindu weekday and ishta kaal)'),
        ('समय क्षेत्र', 'Time zone used', tzs + (' (युद्धकालीन समय)' if war and war != '00:00:00' else ''), tzs + (' (war time)' if war and war != '00:00:00' else '')),
        ('राहु-केतु का बल', 'Rahu and Ketu dignity', 'कई मतों में से एक मत के अनुसार', 'Follows one of several traditional views'),
    ]
    return rows


def settings_html(c, T, P, opts=None):
    """A small table of the settings, for a report's method section."""
    rows = ''.join(f'<tr><td>{T(a, b)}</td><td>{P(x, y)}</td></tr>' for a, b, x, y in settings_rows(c, opts))
    table = f'<table class="t settings"><tbody>{rows}</tbody></table>'
    table += f'<p class="small">{P("ग्रहों के अंश और समय गणना के परिणाम हैं। इन्हें दिए गए समय, स्थान और पद्धति से जाँचा जा सकता है। राहु और केतु चंद्र कक्षा के गणितीय बिंदु हैं, भौतिक ग्रह नहीं। जीवन से जुड़े अर्थ पारंपरिक व्याख्याएँ हैं, निश्चित भविष्यवाणी नहीं।", "Planetary degrees and dates are calculated values. You can check them using the time, location and settings above. Rahu and Ketu are calculated lunar nodes, not physical planets. Life readings are traditional interpretations, not definite predictions.")}</p>'
    differences = getattr(c, "position_discrepancies", None)
    if differences is None:
        return table + f'<p class="small">{P("इस रिपोर्ट में दोनों गणना-मार्गों का मिलान उपलब्ध नहीं है।", "The comparison of the two calculation paths is not available in this report.")}</p>'
    note = P("दोनों गणनाएँ स्विस एफेमेरिस पर आधारित हैं। हम राशि और अंश मिलाते हैं। लग्न और सूर्य से शनि तक के लिए अंतर 1 कला से कम और राहु व केतु के लिए 2 कला से कम होना चाहिए।",
             "Both calculations use Swiss Ephemeris. We compare signs and longitudes. Signs must agree, with differences below 1 arcminute for the ascendant and Sun through Saturn, and below 2 arcminutes for Rahu and Ketu.")
    if not differences:
        note += " " + P("लग्न और सभी नौ ग्रह-बिंदु इस मिलान में निर्धारित सीमा के भीतर हैं।", "The ascendant and all nine chart bodies passed this comparison within its stated tolerances.")
    else:
        note += " " + P("कुछ स्थितियाँ अलग हैं या उपलब्ध नहीं हैं। कृपया उनकी जाँच करें।",
                        "Some positions differ or are missing. Please review them.") + " " + ", ".join(differences)
    return table + f'<p class="small">{note}</p>'
