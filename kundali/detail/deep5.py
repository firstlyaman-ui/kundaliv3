"""Deeper plain-language readings for the full detail report: Moon sign, birth star, Sun sign, house topics, kind of work,
marriage-linked periods, per-period readings and a year-by-year outlook.
Every reading comes from kb_deep.json, whose points were each found in two or more independent works (the evidence
ledger with locators is kept privately). Rules are registered into the same gate (GATE/KB) that ok2() reads, so the
report's rule-use test covers them. No source names are stored here or printed."""
import os, json, datetime as dt
from .report_detail import GATE, KB, ok2
from ..engine import LORD, SIGNS_HI, NAK_HI
from ..lex import SIGN_EN, NAK_EN, ORD_EN

KBD = json.load(open(os.path.join(os.path.dirname(__file__), 'kb_deep.json')))
for _i, _e in KBD.items():
    GATE[_i] = [_e['n'], _e['conflict']]
    KB[_i] = {'cat': _e['cat'], 'cond': {'type': _e['cat']}, 'conf': 'agreed', 'conflict': bool(_e['conflict']), 'use': _e['use']}

P2 = {'Sun':'सूर्य','Moon':'चंद्रमा','Mars':'मंगल','Mercury':'बुध','Jupiter':'गुरु','Venus':'शुक्र','Saturn':'शनि','Rahu':'राहु','Ketu':'केतु'}
WDAY = {'Sun': ('रविवार', 'Sunday'), 'Moon': ('सोमवार', 'Monday'), 'Mars': ('मंगलवार', 'Tuesday'), 'Mercury': ('बुधवार', 'Wednesday'),
        'Jupiter': ('गुरुवार', 'Thursday'), 'Venus': ('शुक्रवार', 'Friday'), 'Saturn': ('शनिवार', 'Saturday')}
# short topic labels for tables (taken from the agreed house topics in kb_deep HSIG-xx)
TOPIC = {1: ('आप ख़ुद: शरीर और स्वभाव', 'yourself: body and nature'), 2: ('धन और परिवार', 'money and family'), 3: ('हिम्मत और भाई-बहन', 'courage and siblings'),
         4: ('घर, माता, संपत्ति', 'home, mother, property'), 5: ('पढ़ाई और संतान', 'learning and children'), 6: ('विरोधी और रोज़ की सेहत', 'rivals and daily health'),
         7: ('विवाह और साझेदारी', 'marriage and partnership'), 8: ('विरासत और रुकावटें', 'inheritance and obstacles'), 9: ('भाग्य और धर्म', 'fortune and faith'),
         10: ('काम-काज और पद', 'career and status'), 11: ('आमदनी और लाभ', 'income and gains'), 12: ('ख़र्च', 'expenses')}
LEGEND = ('* = यह बात किसी एक पारंपरिक स्रोत से ली गई है, या इस पर ग्रंथों में मतभेद है; इसे केवल संकेत मानें।',
          '* = drawn from a single traditional source, or a point where the texts differ; treat it as indicative only.')
LDK = {0: 0, 4: 0, 8: 0, 1: 1, 5: 1, 9: 1, 2: 2, 6: 2, 10: 2, 3: 3, 7: 3, 11: 3}
SCALE = {'exalted': ('पूरे', 'in full'), 'moolatrikona': ('लगभग तीन-चौथाई', 'to about three-quarters'), 'own': ('लगभग आधे', 'to about half'),
         'friend': ('लगभग एक-चौथाई', 'to about a quarter'), 'great friend': ('लगभग एक-चौथाई', 'to about a quarter')}


class Deep:
    def __init__(s, c, F, V, RU, T, ms, nak, BEN, MAL, aspects_of, dd, gtxt, sure, male, now):
        s.c, s.F, s.V, s.RU, s.T, s.ms, s.nak = c, F, V, RU, T, ms, nak
        s.BEN, s.MAL, s.asp, s.dd, s.gtxt, s.sure, s.male, s.now = BEN, MAL, aspects_of, dd, gtxt, sure, male, now
        s.lims = []   # (hi, en) lines for the Limitations appendix
        s.ast = []    # asterisk entries printed (single source or texts partly differ)

    # -- rule text (gated) ------------------------------------------------------------------------------------
    def tx(s, i):
        e = KBD.get(i)
        if not e or not e['en'] or not ok2(i): return None
        s.RU.used.append(i); return (e['hi'], e['en'])
    def P(s, hi, en): return f'<p>{s.T(hi, en)}</p>'
    def topics(s, h):
        x = s.tx(f'HSIG-{h:02d}'); return x if x else TOPIC[h]

    # -- 2. Avakhada ---------------------------------------------------------------------------------------------
    def avakhada(s, kv, term=None):
        a = s.c.avakahada(); T = s.T
        rows = [(T('वर्ण', 'Varna'), T(*a['varna'])), (T('वश्य', 'Vashya'), T(*a['vashya'])), (T('योनि', 'Yoni'), T(*a['yoni'])),
                (T('गण', 'Gana'), T(*a['gana'])), (T('नाड़ी', 'Nadi'), T(*a['nadi'])), (T('युंजा', 'Yunja'), T(*a['yunja'])),
                (T('तत्त्व (चंद्र राशि)', 'Element (Moon sign)'), T(*a['tattva'])), (T('राशि-पाया', 'Paya (by Moon’s house)'), T(*a['rashi_paya'])),
                (T('राशि / राशि-स्वामी', 'Moon sign / its lord'), T(f'{SIGNS_HI[a["rashi"]]} / {P2[a["rashi_lord"]]}', f'{SIGN_EN[a["rashi"]]} / {a["rashi_lord"]}')),
                (T('नाम का पहला अक्षर (नक्षत्र-पद से)', 'Name syllable (from the nakshatra pada)'), a['syllable'] + ' · ' + T('इस नक्षत्र के चारों पद: ', 'all four padas: ') + ', '.join(a['all_syl'])),
                (T('गंडमूल नक्षत्र', 'Gandmool nakshatra'), T('हाँ', 'yes') if a['gandmool'] else T('नहीं', 'no'))]
        o = f'<h3 class="s" id="avakhada">{T("अवकहड़ा चक्र", "Avakhada details")}</h3>'
        o += s.P('ये जन्म-नक्षत्र और चंद्र राशि से निकलने वाले मानक गुण हैं। इनका उपयोग नाम का अक्षर चुनने और विवाह-मिलान (गुण मिलान) में होता है।',
                 'These are the standard attributes that follow from the birth star and the Moon sign. They are used to choose a name syllable and in marriage matching (guna milan).')
        return o + kv(rows)

    # -- 2. nature from Moon sign, birth star, Sun sign ----------------------------------------------------------
    def nature(s):
        c, T = s.c, s.T; ms, nak = s.ms, s.nak; o = ''
        o += f'<h3 class="s" id="moon-nature">{T("चंद्र राशि, जन्म नक्षत्र और सूर्य राशि से स्वभाव", "Your nature from the Moon sign, birth star and Sun sign")}</h3>'
        o += s.P('भारतीय परंपरा में स्वभाव और मन को सबसे पहले चंद्र राशि और जन्म नक्षत्र से पढ़ा जाता है; सूर्य की राशि उसमें आत्मविश्वास और काम करने के ढंग का रंग जोड़ती है। नीचे केवल वे गुण हैं जिन पर पुराने ग्रंथ सहमत हैं।',
                 'In the Indian tradition, temperament and mind are read first from the Moon sign and the birth star; the Sun’s sign adds the colour of confidence and working style. Only the traits on which the old texts agree are given below.')
        x = s.tx(f'MOONX-{ms+1:02d}')
        if x:
            o += s.P(f'<b>चंद्र {SIGNS_HI[ms]} में:</b> {x[0]}। <span class="why">(कारण: जन्म के समय चंद्रमा {SIGNS_HI[ms]} राशि में था।)</span>',
                     f'<b>Moon in {SIGN_EN[ms]}:</b> you tend to be {x[1]}. <span class="why">(Because the Moon was in {SIGN_EN[ms]} at birth.)</span>')
            two = s.tx(f'MOONX-TWO-{ms+1:02d}')
            if two: o += s.P(two[0][:1].upper() + two[0][1:] + '।', two[1][:1].upper() + two[1][1:] + '.')
            cav = s.tx('MOONX-CAVEAT')
            mods = [p for p in ('Sun', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu') if c.sign(p) == ms]
            asp = [p for p in ('Sun', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn') if c.house('Moon') in s.asp(p) and p not in mods]
            if cav:
                extra_h = (' आपकी कुंडली में ' + (f'चंद्रमा के साथ {", ".join(P2[p] for p in mods)} बैठे हैं' if mods else '') + ('; ' if mods and asp else '') + (f'{", ".join(P2[p] for p in asp)} चंद्रमा को देखते हैं' if asp else '') + ', इसलिए इन ग्रहों का रंग भी इन गुणों में मिलेगा।') if (mods or asp) else ' आपकी कुंडली में चंद्रमा के साथ कोई ग्रह नहीं बैठा और कोई उसे सीधे नहीं देखता, इसलिए ये गुण साफ़ दिखने चाहिए।'
                extra_e = (' In your chart ' + (f'{", ".join(mods)} sit{"s" if len(mods) == 1 else ""} with the Moon' if mods else '') + ('; ' if mods and asp else '') + (f'{", ".join(asp)} aspect{"s" if len(asp) == 1 else ""} the Moon' if asp else '') + ', so ' + ('those planets colour' if len(mods) + len(asp) > 1 else 'that planet colours') + ' these traits as well.') if (mods or asp) else ' In your chart no planet sits with or directly aspects the Moon, so these traits should show clearly.'
                o += f'<div class="note">{T(cav[0][:1].upper() + cav[0][1:] + "।" + extra_h, cav[1][:1].upper() + cav[1][1:] + "." + extra_e)}</div>'
        else:
            s.lims.append(('चंद्र राशि के गुण: इस राशि के लिए ग्रंथों में सहमति वाले गुण नहीं मिले।', 'Moon-sign traits: no agreed traits were found for this sign.'))
        x = s.tx(f'NAKX-{nak+1:02d}')
        if x:
            o += s.P(f'<b>जन्म नक्षत्र {NAK_HI[nak]}:</b> ग्रंथों में सहमति वाले गुण: {x[0]}। <span class="why">(कारण: जन्म के समय चंद्रमा {NAK_HI[nak]} नक्षत्र में था।)</span>',
                     f'<b>Birth star {NAK_EN[nak]}:</b> the old texts agree on these traits: {x[1]}. <span class="why">(Because the Moon was in {NAK_EN[nak]} at birth.)</span>')
        else:
            s.lims.append((f'जन्म नक्षत्र {NAK_HI[nak]} के गुण: ग्रंथों के वर्णन आपस में मेल नहीं खाते (या केवल कठोर बातें कहते हैं), इसलिए नहीं छापे गए।',
                           f'Birth-star traits for {NAK_EN[nak]}: the texts do not agree with each other (or agree only on harsh points), so none are printed.'))
        sn = c.sign('Sun'); x = s.tx(f'SUNX-{sn+1:02d}')
        if x:
            o += s.P(f'<b>सूर्य {SIGNS_HI[sn]} में:</b> {x[0]}। <span class="why">(कारण: सूर्य {SIGNS_HI[sn]} राशि में है।)</span>',
                     f'<b>Sun in {SIGN_EN[sn]}:</b> {x[1][:1].upper() + x[1][1:]}. <span class="why">(Because the Sun is in {SIGN_EN[sn]}.)</span>')
        else:
            s.lims.append((f'सूर्य {SIGNS_HI[sn]} में: ग्रंथ केवल कठोर बातों पर सहमत हैं, इसलिए नहीं छापा गया।', f'Sun in {SIGN_EN[sn]}: the texts agree only on harsh points, so nothing is printed.'))
        return o

    # -- colour and weekday of the Lagna lord ------------------------------------------------------------------
    def colour_day(s):
        T = s.T; lo = LORD[s.c.lagna]
        x = s.tx(f'PCOL-{lo.upper()}')
        if not x: return ''
        return s.P(f'<b>लग्न-स्वामी का रंग और वार:</b> आपका लग्न-स्वामी {P2[lo]} है। पुराने ग्रंथों में {P2[lo]} का रंग {x[0]} बताया गया है और उसका वार {WDAY[lo][0]} है। बहुत से लोग इसी रंग और वार को अपने लिए शुभ मानते हैं।',
                   f'<b>Colour and weekday of your Lagna lord:</b> your Lagna lord is {lo}. The old texts give {lo}’s colour as {x[1]}, and its weekday is {WDAY[lo][1]}. Many people treat this colour and day as favourable for themselves.')

    # -- per-house overall line ----------------------------------------------------------------------------------
    def house_intro(s, h):
        x = s.topics(h); T = s.T
        return s.P(f'{h}वाँ भाव {x[0]} का है।', f'The {ORD_EN[h-1]} house covers {x[1]}.')
    def house_judge(s, h):
        c, F, T = s.c, s.F, s.T
        if not ok2('BHAVA-JUDGE'): return ''
        s.RU.used.append('BHAVA-JUDGE')
        lo = s.V.lord(h); dg = F.P[lo]['dig']; good, bad = [], []
        ben_in = [p for p in s.BEN if c.house(p) == h]
        if ben_in: good.append(T(f'शुभ ग्रह {", ".join(P2[p] for p in ben_in)} इसी भाव में है', f'the gentle planet{"s" if len(ben_in) > 1 else ""} {", ".join(ben_in)} sit{"" if len(ben_in) > 1 else "s"} in this house'))
        if dg in ('exalted', 'own', 'moolatrikona'):
            good.append(T(f'इसका स्वामी {P2[lo]} {"उच्च" if dg == "exalted" else "अपनी"} राशि में है', f'its lord {lo} is in its {"exaltation" if dg == "exalted" else "own"} sign'))
        if dg == 'debilitated': bad.append(T(f'इसका स्वामी {P2[lo]} नीच राशि में है', f'its lord {lo} is in its sign of debilitation'))
        if good and not bad:
            return s.P(f'<b>कुल मिलाकर:</b> यह क्षेत्र अच्छा साथ देता है, क्योंकि {"; ".join(good)}।', f'<b>In short:</b> this area is well supported, because {"; and ".join(good)}.')
        if bad and not good:
            return s.P(f'<b>कुल मिलाकर:</b> इस क्षेत्र में धीरज और मेहनत ज़्यादा लगती है, क्योंकि {"; ".join(bad)}।', f'<b>In short:</b> this area asks for more patience and effort, because {"; and ".join(bad)}.')
        if good and bad:
            return s.P(f'<b>कुल मिलाकर:</b> मिला-जुला: {"; ".join(good)}, पर {"; ".join(bad)}।', f'<b>In short:</b> mixed: {"; and ".join(good)}, but {"; and ".join(bad)}.')
        return s.P(f'<b>कुल मिलाकर:</b> इस भाव में न कोई ख़ास सहारा है न कोई ख़ास दबाव ({P2[lo]} {s.state_hi(lo)} है), इसलिए इसके नतीजे मुख्य रूप से उन दशाओं में दिखते हैं जो इसे सक्रिय करती हैं (खंड 11)।',
                   f'<b>In short:</b> nothing in this house stands out as a strong support or a strong strain (its lord {lo} is {s.state_en(lo)}), so its results show mainly in the periods that activate it (section 11).')
    def state_en(s, p):
        return {'exalted': 'exalted', 'moolatrikona': 'in its moolatrikona sign', 'own': 'in its own sign', 'great friend': 'in a close friend’s sign', 'friend': 'in a friend’s sign',
                'neutral': 'in a neutral sign', 'enemy': 'in an enemy’s sign', 'great enemy': 'in a strong enemy’s sign', 'debilitated': 'debilitated'}.get(s.F.P[p]['dig'], 'in a neutral sign')
    def state_hi(s, p):
        return {'exalted': 'उच्च का', 'moolatrikona': 'मूलत्रिकोण में', 'own': 'अपनी राशि में', 'great friend': 'घनिष्ठ मित्र की राशि में', 'friend': 'मित्र की राशि में',
                'neutral': 'सम राशि में', 'enemy': 'शत्रु की राशि में', 'great enemy': 'घोर शत्रु की राशि में', 'debilitated': 'नीच का'}.get(s.F.P[p]['dig'], 'सम राशि में')

    # -- career fields ----------------------------------------------------------------------------------------------
    def career(s):
        c, T = s.c, s.T
        rule = s.tx('KARMA-RULE')
        if not rule: return ''
        if not s.sure:
            s.lims.append(('काम का प्रकार नवांश से पढ़ा जाता है; जन्म-समय पक्का न होने से यह भाग नहीं छापा गया।', 'The kind of work is read from the Navamsa; because the birth time is not confirmed, this part is not printed.'))
            return ''
        refs = [('लग्न', 'the Lagna', c.lagna), ('चंद्र', 'the Moon', c.sign('Moon')), ('सूर्य', 'the Sun', c.sign('Sun'))]
        rows = []; seen = {}
        for rh, re_, base in refs:
            l10 = LORD[(base + 9) % 12]; ns = c.varga(l10, 9); nl = LORD[ns]
            rows.append((rh, re_, l10, ns, nl)); seen.setdefault(nl, []).append(re_)
        o = f'<h4 class="rel">{T("किस तरह का काम आपको जमता है", "The kind of work that suits you")}</h4>'
        o += s.P(f'पुराने ग्रंथ कहते हैं कि {rule[0]}।', f'The old texts say that {rule[1]}.')
        items = []
        for rh, re_, l10, ns, nl in rows:
            f_ = s.tx(f'KARMA-{nl.upper()}')
            if not f_: continue
            items.append(T(f'<b>{rh} से:</b> 10वें का स्वामी {P2[l10]} नवांश में {SIGNS_HI[ns]} राशि में है, जिसका स्वामी {P2[nl]} है। इसलिए: {f_[0]}।',
                           f'<b>From {re_}:</b> the 10th lord {l10} sits in {SIGN_EN[ns]} in the Navamsa, whose lord is {nl}. So: {f_[1]}.'))
        o += '<ul class="pts">' + ''.join(f'<li>{x}</li>' for x in items) + '</ul>'
        rep = [p for p, v in seen.items() if len(v) > 1]
        if rep:
            o += s.P(f'{", ".join(P2[p] for p in rep)} एक से ज़्यादा गिनती में आता है, इसलिए उससे जुड़े काम सबसे साफ़ संकेत हैं।',
                     f'{", ".join(rep)} comes up from more than one starting point, so the work linked with it is the clearest pointer.')
        else:
            o += s.P('तीनों गिनतियाँ अलग ग्रहों की ओर इशारा करती हैं; ग्रंथ इनमें से सबसे बलवान को मुख्य मानते हैं, और एक मत तीनों को साथ देखने को कहता है। ये काम के क्षेत्र हैं, नौकरी का नाम नहीं; आज के ज़माने के मिलते-जुलते काम भी इसी में गिने जा सकते हैं।',
                     'The three counts point to different planets; the texts take the strongest of them as the main one, and one view asks that all three be read together. These are fields of work, not job titles; their modern equivalents count too.')
        return o

    # -- marriage-linked periods ------------------------------------------------------------------------------------
    def marriage_windows(s, nd):
        c, F, T = s.c, s.F, s.T
        rule = s.tx('MARR-TIME')
        if not rule: return ''
        lo7 = s.V.lord(7)
        cand = {lo7: T('7वें का स्वामी', '7th lord') + (T(' (शुक्र के साथ)', ' (with Venus)') if lo7 != 'Venus' and F.conj(lo7, 'Venus') else '')}
        for p in ('Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu'):
            if p == lo7: continue
            if c.house(p) == 7: cand.setdefault(p, T('7वें भाव में बैठा', 'sits in the 7th'))
            elif F.conj(p, lo7): cand.setdefault(p, T('7वें के स्वामी के साथ', 'with the 7th lord'))
        nxt = {}
        for h in (9, 10):
            p = s.V.lord(h)
            if p not in cand: nxt[p] = T(f'{h}वें का स्वामी', f'{h}th lord')
        o = f'<h4 class="rel">{T("विवाह से जुड़े समय", "Periods linked with marriage")}</h4>'
        o += s.P(f'पुराने ग्रंथों के अनुसार {rule[0]}।', f'By the old texts, {rule[1]}.')
        o += s.P('आपकी कुंडली में पहली पंक्ति के ग्रह: ' + '; '.join(f'{P2[p]} ({w})' for p, w in cand.items()) + '। अगली पंक्ति: ' + ('; '.join(f'{P2[p]} ({w})' for p, w in nxt.items()) or '—') + '।',
                 'In your chart, the first-line planets are: ' + '; '.join(f'{p} ({w})' for p, w in cand.items()) + '. Next in line: ' + ('; '.join(f'{p} ({w})' for p, w in nxt.items()) or '—') + '.')
        b0 = c.local + dt.timedelta(days=int(365.25 * 18)); b1 = c.local + dt.timedelta(days=int(365.25 * 45))
        rows = []
        for k in sorted(F.ads_between(b0, b1), key=lambda k: F.T[k][0]):
            md, ad = k
            if md in cand or ad in cand:
                a0, a1 = F.T[k]; age = lambda d: int((d - c.local).days / 365.25)
                strength = T('दोनों स्तर जुड़े', 'both levels linked') if (md in cand or md in nxt) and (ad in cand or ad in nxt) else T('एक स्तर जुड़ा', 'one level linked')
                when = T('बीत चुका', 'past') if a1 < s.now else (T('चल रहा', 'running') if a0 <= s.now else T('आगे', 'ahead'))
                rows.append((f'{s.T(P2[md], md)}–{s.T(P2[ad], ad)}', f'{nd(max(a0, b0))} – {nd(min(a1, b1))}', (f'{age(max(a0, b0))}–{age(min(a1, b1))}' if age(min(a1, b1)) > age(max(a0, b0)) else f'{age(max(a0, b0))}'), strength, when))
        both = [r for r in rows if r[3] == T('दोनों स्तर जुड़े', 'both levels linked')]
        if len(both) >= 3: rows = both
        if rows:
            o += '<table class="d sm"><tr>' + ''.join(f'<th>{h_}</th>' for h_ in (T('अवधि', 'Period'), T('कब से – कब तक', 'From – to'), T('उम्र', 'Age'), T('जुड़ाव', 'Link'), T('स्थिति', 'Status'))) + '</tr>' + \
                 ''.join('<tr>' + ''.join(f'<td>{v}</td>' for v in r) + '</tr>' for r in rows) + '</table>'
            o += s.P('18 से 45 साल की उम्र के बीच की वे अंतर्दशाएँ दिखाई गई हैं जिनमें बड़े या छोटे समय का ग्रह ऊपर की पहली पंक्ति में है (जहाँ काफ़ी हों, वहाँ केवल वे जिनमें दोनों स्तर जुड़े हैं)। बीते हुए समय से आप ख़ुद देख सकते हैं कि नियम आपकी कुंडली पर कितना बैठता है। जो पहले से विवाहित हैं, उनके लिए ये समय साझेदारी और जीवनसाथी से जुड़े विषयों को आगे लाने वाले माने जाते हैं।',
                     'Shown are the sub-periods between ages 18 and 45 in which the main or sub-period planet is one of the first-line planets above (where there are enough, only those in which both levels are linked). The past ones let you check for yourself how well the rule fits your chart. For people already married, these periods are taken to bring partnership and spouse-related matters forward.')
        s.lims.append(('विवाह का समय: गुरु के गोचर और ग्रहों के अंश जोड़ने वाले तरीके, और शनि की दृष्टि से देर होने का नियम केवल एक ग्रंथ में मिले, इसलिए नहीं लगाए गए।',
                       'Marriage timing: the Jupiter-transit and longitude-sum methods, and the rule that Saturn’s aspect delays marriage, were found in one work only, so they are not applied.'))
        return o

    # -- per-period reading --------------------------------------------------------------------------------------
    def period_reading(s, md, ad):
        """Plain reading for a sub-period from the houses its planet sits in and rules, its state and its place from the main-period planet."""
        c, F, T = s.c, s.F, s.T
        hs = [c.house(ad)] + [h for h in F.owns(ad) if h != c.house(ad)]
        if not ok2('DASHA-GEN-SPEC'): return ('', '', 'mixed')
        s.RU.used.append('DASHA-GEN-SPEC')
        th = '; '.join(s.topics(h)[0] for h in hs); te = '; '.join(s.topics(h)[1] for h in hs)
        own = F.owns(ad)
        why_h = f'{P2[ad]} {c.house(ad)}वें भाव में बैठा है' + (f' और भाव {", ".join(map(str, own))} का स्वामी है' if own else '')
        why_e = f'{ad} sits in the {ORD_EN[c.house(ad)-1]} house' + (f' and rules house{"s" if len(own) > 1 else ""} {" and ".join(map(str, own))}' if own else '')
        hi = f'इस समय ये विषय आगे आते हैं: {th}। <span class="why">(कारण: {why_h}; हर दशा उन भावों का फल देती है जिनमें ग्रह बैठा है और जिनका वह स्वामी है।)</span>'
        en = f'This period brings these matters forward: {te}. <span class="why">(Because {why_e}; a period gives the results of the houses its planet sits in and rules.)</span>'
        tone = 'mixed'
        dg = F.P[ad]['dig']
        if dg in SCALE and ok2('DASHA-DIGNITY-SCALE'):
            s.RU.used.append('DASHA-DIGNITY-SCALE')
            hi += f' {P2[ad]} {s.state_hi(ad)} है, इसलिए पुराने पैमाने से इसके अच्छे फल {SCALE[dg][0]} मिलते हैं।'
            en += f' {ad} is {s.state_en(ad)}, so by the classical scale its good results come {SCALE[dg][1]}.'
        if md != ad and ok2('DASHA-AD-FROM-MD'):
            s.RU.used.append('DASHA-AD-FROM-MD'); f_ = s.V.frm(md, ad)
            if f_ in (6, 8, 12):
                hi += f' {P2[ad]} बड़े समय के ग्रह {P2[md]} से {f_}वें (कठिन) स्थान पर है, इसलिए इस समय थोड़ी सावधानी और धीरज चाहिए।'
                en += f' {ad} is {ORD_EN[f_-1]} from the main-period planet {md}, a difficult position, so this time needs some care and patience.'; tone = 'care'
            else:
                hi += f' {P2[ad]} बड़े समय के ग्रह {P2[md]} से {f_}वें स्थान पर है, जो अच्छी जगह है, इसलिए यह समय आम तौर पर साथ देता है।'
                en += f' {ad} is {ORD_EN[f_-1]} from the main-period planet {md}, a comfortable position, so this time tends to be supportive.'; tone = 'good'
        return hi, en, tone

    # -- planet by planet ----------------------------------------------------------------------------------------
    def planets(s):
        c, F, T = s.c, s.F, s.T
        if not ok2('DASHA-GEN-SPEC'): return ''
        s.RU.used.append('DASHA-GEN-SPEC')
        o = f'<h3 class="s" id="planet-roles">{T("हर ग्रह आपकी कुंडली में क्या संभालता है", "What each planet looks after in your chart")}</h3>'
        o += s.P('हर ग्रह अपने समय (दशा) में उन भावों के विषय आगे लाता है जिनमें वह बैठा है और जिनका वह स्वामी है। ग्रह की राशि-स्थिति बताती है कि उसके अच्छे फल कितने पूरे मिलेंगे।',
                 'In its own period (dasha) each planet brings forward the matters of the houses it sits in and rules. Its sign condition shows how fully its good results arrive.')
        items = []
        for p in ('Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu'):
            hs = [c.house(p)] + [h for h in F.owns(p) if h != c.house(p)]
            th = '; '.join(s.topics(h)[0] for h in hs); te = '; '.join(s.topics(h)[1] for h in hs)
            own = F.owns(p)
            wh = f'{c.house(p)}वें भाव में' + (f', भाव {", ".join(map(str, own))} का स्वामी' if own else '')
            we = f'in the {ORD_EN[c.house(p)-1]} house' + (f', ruling house{"s" if len(own) > 1 else ""} {" and ".join(map(str, own))}' if own else '')
            dg = F.P[p]['dig']; sc_h = sc_e = ''
            if dg in SCALE and ok2('DASHA-DIGNITY-SCALE'):
                s.RU.used.append('DASHA-DIGNITY-SCALE')
                sc_h = f' यह {s.state_hi(p)} है, इसलिए इसके अच्छे फल {SCALE[dg][0]} मिलते हैं।'; sc_e = f' It is {s.state_en(p)}, so its good results come {SCALE[dg][1]}.'
            items.append(T(f'<b>{P2[p]}</b> ({wh}): {th}।{sc_h}', f'<b>{p}</b> ({we}): {te}.{sc_e}'))
        return o + '<ul class="pts">' + ''.join(f'<li>{x}</li>' for x in items) + '</ul>'

    # -- asterisk entries (one solid source, or the texts only partly agree): printed with a trailing " *",
    #    never counted as gated rule use (RU.used), recorded in s.ast so tests can check them -----------------------
    def ax(s, i):
        e = KBD.get(i)
        if not e or not e['en'] or e.get('status') != 'asterisk': return None
        s.ast.append(i); return (e['hi'] + ' *', e['en'] + ' *')
    def any_(s, i):
        x = s.tx(i) if KBD.get(i, {}).get('status') == 'pass' else None
        return x or s.ax(i)
    def legend(s):
        return f'<p class="ast-legend">{s.T(LEGEND[0], LEGEND[1])}</p>'

    # -- 3. planets in signs (Mars to Saturn) ------------------------------------------------------------------------
    def sign_traits(s):
        c, T = s.c, s.T; items = []
        for p in ('Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn'):
            sg = c.sign(p); i = f'PSX-{p.upper()}-{sg+1:02d}'
            x = s.any_(i)
            if not x:
                s.lims.append((f'{P2[p]} {SIGNS_HI[sg]} में: ग्रंथ केवल कठोर बातों पर सहमत हैं, इसलिए नहीं छापा गया।', f'{p} in {SIGN_EN[sg]}: the texts agree only on harsh points, so nothing is printed.'))
                continue
            if p == 'Venus' and sg == 4:
                y = s.ax('PSX-VENUS-05B')
                if y: x = (x[0] + '; ' + y[0], x[1] + '; ' + y[1])
            items.append(T(f'<b>{P2[p]} {SIGNS_HI[sg]} में:</b> {x[0]}।', f'<b>{p} in {SIGN_EN[sg]}:</b> {x[1][:1].upper() + x[1][1:]}.'))
        if not items: return ''
        o = f'<h3 class="s" id="planet-signs">{T("राशि के अनुसार ग्रहों के गुण", "What each planet’s sign adds")}</h3>'
        o += s.P('मंगल से शनि तक हर ग्रह जिस राशि में बैठा है, उससे स्वभाव और जीवन में कुछ रंग जुड़ते हैं। नीचे बिना निशान वाली बातें दो ग्रंथों में सहमत हैं।',
                 'Each planet from Mars to Saturn adds some colour to your nature and life through the sign it sits in. Points without a mark are agreed by two works.')
        o += '<ul class="pts">' + ''.join(f'<li>{x}</li>' for x in items) + '</ul>'
        cv = s.any_('PSX-CAVEAT')
        if cv: o += s.P(cv[0][:1].upper() + cv[0][1:] + '।', cv[1][:1].upper() + cv[1][1:] + '.')
        return o

    # -- 10. spouse nature in a man's chart -----------------------------------------------------------------------
    def spouse_male(s):
        c, F = s.c, s.F; out = []
        s7 = (c.lagna + 6) % 12; in7 = [p for p in ('Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn') if c.house(p) == 7]
        ben_sign = LORD[s7] in s.BEN
        ben_in = [p for p in in7 if p in s.BEN]
        ben_asp = [p for p in s.BEN if 7 in s.asp(p)] if s.asp else []
        if ben_sign or ben_in or ben_asp:
            x = s.tx('SPM-BEN7')
            if x:
                why_h = []; why_e = []
                if ben_sign: why_h.append(f'7वीं राशि {SIGNS_HI[s7]} शुभ ग्रह {P2[LORD[s7]]} की है'); why_e.append(f'the 7th sign {SIGN_EN[s7]} belongs to {LORD[s7]}, a gentle planet')
                if ben_in: why_h.append(f'7वें में {", ".join(P2[p] for p in ben_in)}'); why_e.append(f'{", ".join(ben_in)} in the 7th')
                if ben_asp: why_h.append(f'7वें पर {", ".join(P2[p] for p in ben_asp)} की दृष्टि'); why_e.append(f'{", ".join(ben_asp)} aspecting the 7th')
                out.append(s.T(f'{x[0][:1].upper() + x[0][1:]}। <span class="why">(कारण: {"; ".join(why_h)}।)</span>', f'{x[1][:1].upper() + x[1][1:]}. <span class="why">(Why: {"; ".join(why_e)}.)</span>'))
        if 'Moon' in in7:
            x = s.tx('SPM-MOON7')
            if x: out.append(s.T(x[0] + '।', x[1][:1].upper() + x[1][1:] + '.'))
        if 'Jupiter' in in7:
            x = s.ax('SPM-JUP7')
            if x: out.append(s.T(x[0] + '।', x[1][:1].upper() + x[1][1:] + '.'))
        if 'Venus' in in7 and F.P['Venus']['dig'] in ('exalted', 'moolatrikona', 'own', 'great friend', 'friend'):
            x = s.ax('SPM-VEN7')
            if x: out.append(s.T(x[0] + '।', x[1][:1].upper() + x[1][1:] + '.'))
        if F.P['Venus']['dig'] in ('exalted', 'moolatrikona', 'own'):
            x = s.ax('SPM-VENDIG')
            if x: out.append(s.T(x[0] + '।', x[1][:1].upper() + x[1][1:] + '.'))
        s.lims.append(('जीवनसाथी के बारे में कठोर बातें (जो कुछ ग्रंथ कहते हैं) नहीं छापी गईं।', 'Harsh readings about the spouse found in some texts are not printed.'))
        return out

    # -- 10. sources of wealth ------------------------------------------------------------------------------------
    def wealth(s):
        c, T = s.c, s.T
        rule = s.tx('WEALTH-RULE')
        if not rule: return ''
        o = f'<h3 class="s" id="wealth-src">{T("धन किन रास्तों से आता है", "Where money tends to come from")}</h3>'
        o += s.P(rule[0][:1].upper() + rule[0][1:] + '।', rule[1][:1].upper() + rule[1][1:] + '.')
        items = []
        for p in ('Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn'):
            fl = c.house(p) == 10; fm = (c.sign(p) - s.ms) % 12 == 9
            if not (fl or fm): continue
            x = s.tx(f'WEALTH-{p.upper()}')
            if not x: continue
            wh = ' और '.join((['लग्न'] if fl else []) + (['चंद्र'] if fm else [])); we = ' and the '.join((['Lagna'] if fl else []) + (['Moon'] if fm else []))
            items.append(T(f'<b>{P2[p]}</b> ({wh} से 10वें): {x[0]}।', f'<b>{p}</b> (10th from the {we}): through {x[1]}.'))
        if items: o += '<ul class="pts">' + ''.join(f'<li>{x}</li>' for x in items) + '</ul>'
        else: o += s.P('लग्न या चंद्र से 10वें भाव में कोई ग्रह नहीं है; ऐसे में धन मुख्य रूप से ऊपर बताए काम के प्रकार से आता माना जाता है।',
                       'No planet sits in the 10th house from the Lagna or the Moon, so money is read mainly through the kind of work described above.')
        return o

    # -- 10. body map and constitution (signification only; no illness statements) --------------------------------
    def body(s):
        c, T = s.c, s.T
        o = f'<h3 class="s" id="body-map">{T("शरीर-चक्र और प्रकृति", "Body map and constitution")}</h3>'
        o += s.P('यह भाग केवल पारंपरिक अर्थ बताता है: कौन-सी राशि शरीर के किस हिस्से से और कौन-सा ग्रह किस धातु और प्रकृति से जुड़ा माना जाता है। यह किसी बीमारी की भविष्यवाणी या चिकित्सा सलाह नहीं है।',
                 'This part gives traditional meanings only: which sign is linked with which part of the body, and which planet with which body tissue and temperament. It is not a prediction of any illness and not medical advice.')
        rows = []
        for n in range(1, 13):
            x = s.any_(f'HLT-BODY-{n:02d}')
            if x: rows.append([T(SIGNS_HI[n-1], SIGN_EN[n-1]), T(x[0], x[1])])
        own = s.ax('HLT-OWNMAP')
        if rows:
            o += s.P('राशियों का शरीर-चक्र (मेष से मीन तक):', 'The body map of the signs (Aries to Pisces):')
            o += '<table class="d sm"><tr><th>' + T('राशि', 'Sign') + '</th><th>' + T('शरीर का भाग', 'Part of the body') + '</th></tr>' + ''.join(f'<tr><td>{a}</td><td>{b}</td></tr>' for a, b in rows) + '</table>'
        if own:
            lg = c.lagna
            o += s.P(own[0][:1].upper() + own[0][1:] + f'। आपका लग्न {SIGNS_HI[lg]} है।', own[1][:1].upper() + own[1][1:] + f'. Your rising sign is {SIGN_EN[lg]}.')
        ld = s.ax(f'HLT-LAGNA-{LDK[c.lagna % 12]}')
        if ld: o += s.P(f'<b>लग्न {SIGNS_HI[c.lagna]} की प्रकृति:</b> {ld[0]}।', f'<b>Temperament of your rising sign {SIGN_EN[c.lagna]}:</b> {ld[1]}.')
        it = []
        for p in ('Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn'):
            dh = s.tx(f'HLT-DHATU-{p.upper()}'); ds = s.tx(f'HLT-DOSHA-{p.upper()}')
            if not (dh or ds): continue
            eh = []; ee = []
            if dh: eh.append(f'धातु: {dh[0]}'); ee.append(f'tissue: {dh[1]}')
            if ds:
                dsb = s.ax('HLT-DOSHA-SATURN-B') if p == 'Saturn' else None
                eh.append(f'प्रकृति: {ds[0]}' + (f'; {dsb[0]}' if dsb else '')); ee.append(f'temperament: {ds[1]}' + (f'; {dsb[1]}' if dsb else ''))
            it.append(T(f'<b>{P2[p]}</b> ({c.house(p)}वें भाव में): ' + '; '.join(eh), f'<b>{p}</b> (in the {ORD_EN[c.house(p)-1]} house): ' + '; '.join(ee)))
        if it:
            o += s.P('हर ग्रह शरीर की एक धातु और एक प्रकृति (वात, पित्त, कफ) से जुड़ा माना जाता है:', 'Each planet is linked with one body tissue and a temperament (vata, pitta, kapha):')
            o += '<ul class="pts">' + ''.join(f'<li>{x}</li>' for x in it) + '</ul>'
        s.lims.append(('शरीर की प्रकृति किस ग्रह से तय हो, इस पर (सबसे बलवान ग्रह का नियम) केवल एक ग्रंथ मिला और उसके लिए बल की क्रम-सूची चाहिए, इसलिए नहीं लगाया गया। बीमारियों के योग जानबूझकर नहीं छापे गए।',
                       'Which planet sets your overall temperament (the strongest-planet rule) was found in one work only and needs a strength ranking, so it is not applied. Illness combinations are left out on purpose.'))
        return o

    # -- year by year -------------------------------------------------------------------------------------------
    def years(s, n_years, nd, pl):
        c, F, T = s.c, s.F, s.T
        y0 = s.now.year; rows = []
        for y in range(y0, y0 + n_years):
            per = [k for k in F.T if len(k) == 2 and F.T[k][0] <= dt.datetime(y, 12, 31) and F.T[k][1] >= dt.datetime(y, 1, 1)]
            per = sorted(per, key=lambda k: F.T[k][0])
            pt = ', '.join(f'{pl(k[0])}–{pl(k[1])}' for k in per)
            th = []
            for k in per:
                for h in [c.house(k[1])] + F.owns(k[1]):
                    if TOPIC[h] not in th: th.append(TOPIC[h])
            tr = []
            y_a, y_b = dt.datetime(y, 1, 1), dt.datetime(y, 12, 31, 23)
            for nm in ('Jupiter', 'Saturn'):
                segs = [(y_a, F.sign_at(nm, y_a))] + [(t_, f1) for nm2, t_, f0, f1 in F.ingress_list(y_a, y_b, names=(nm,)) if nm2 == nm]
                seen_h = []
                for t_, sg in segs:
                    hm = (sg - s.ms) % 12 + 1
                    if hm in [q for q, _ in seen_h]: continue
                    seen_h.append((hm, t_))
                parts_h, parts_e = [], []
                for hm, t_ in seen_h:
                    tx = s.gtxt(nm, hm); frm_h = '' if t_ == y_a else f' ({s.dd(t_)} से)'; frm_e = '' if t_ == y_a else f' (from {s.dd(t_)})'
                    parts_h.append(f'चंद्र से {hm}वें{frm_h}' + (f': {tx[0]}' if tx else '')); parts_e.append(f'{ORD_EN[hm-1]} from Moon{frm_e}' + (f': {tx[1]}' if tx else ''))
                tr.append(T(f'<b>{P2[nm]}</b> ' + '; '.join(parts_h), f'<b>{nm}</b> ' + '; '.join(parts_e)))
            rows.append([f'<b>{y}</b>', pt, T(', '.join(t[0] for t in th[:5]), ', '.join(t[1] for t in th[:5])), '<br>'.join(tr)])
        return rows
