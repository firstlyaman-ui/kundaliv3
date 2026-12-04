"""plain couple section (printed only when a partner is added). Plain words. Every printed point is recorded in the trace with
its rule id (kb_couple.json, MR-*; kb_detail.json) and passes the 2-source gate (kb_gate.json); where the old texts disagree,
both views are shown. Not printed: score bands or a pass mark, cancellations not found in two works, gems, symbolic rites."""
import datetime as dt
from ..engine import PL, LORD, NAK_HI, SIGNS_HI
from ..lex import PL_EN, SIGN_EN, NAK_EN, ORD_EN
from .. import guna as _guna
from .report_detail import ok2

KOOTA_PLAIN = {   # (name), (what it compares), meaning rule id
 'varna':   (('वर्ण', 'Varna'), ('दोनों चंद्र राशियों का पारंपरिक वर्ग; सबसे हल्का हिस्सा', 'the traditional ranking of the two Moon signs; the lightest part'), 'MR-MEAN-VARNA'),
 'vashya':  (('वश्य', 'Vashya'), ('आपसी खिंचाव और एक-दूसरे पर असर', 'natural attraction and influence on each other'), 'MR-MEAN-VASHYA'),
 'tara':    (('तारा', 'Tara'), ('एक जन्म-तारे से दूसरे तक की गिनती; साथ का भाग्य और भलाई', 'the count from one birth star to the other; shared fortune and well-being'), 'MR-MEAN-TARA'),
 'yoni':    (('योनि', 'Yoni'), ('जन्म-तारों के पारंपरिक पशु-चिह्न; साथ के जीवन में तालमेल', 'the traditional animal symbols of the birth stars; harmony in life together'), 'MR-MEAN-YONI'),
 'maitri':  (('ग्रह मैत्री', 'Graha maitri'), ('दोनों चंद्र राशियों के मालिक ग्रहों की दोस्ती', 'friendship between the owner planets of the two Moon signs'), 'MR-MEAN-MAITRI'),
 'gana':    (('गण', 'Gana'), ('दोनों के स्वभाव कितनी आसानी से मेल खाते हैं', 'how easily the two temperaments sit together'), 'MR-MEAN-GANA'),
 'bhakoot': (('भकूट', 'Bhakoot'), ('दोनों चंद्र राशियों की दूरी; साथ के जीवन का बहाव', 'the distance between the two Moon signs; the flow of life together'), 'MR-MEAN-BHAKOOT'),
 'nadi':    (('नाड़ी', 'Nadi'), ('जन्म-तारों के तीन समूह; सबसे ज़्यादा वज़न वाला हिस्सा', 'three groups of birth stars; the part with the most weight'), 'MR-MEAN-NADI'),
}
P2 = {'Sun':'सूर्य','Moon':'चंद्रमा','Mars':'मंगल','Mercury':'बुध','Jupiter':'गुरु','Venus':'शुक्र','Saturn':'शनि','Rahu':'राहु','Ketu':'केतु'}
ORD_HI = ['पहले','दूसरे','तीसरे','चौथे','पाँचवें','छठे','सातवें','आठवें','नौवें','दसवें','ग्यारहवें','बारहवें']
GENTLE = ('Jupiter', 'Venus', 'Mercury'); HARSH = ('Saturn', 'Mars', 'Rahu', 'Ketu', 'Sun')
DIST = {1: 'one', 2: 'dw', 12: 'dw', 5: 'np', 9: 'np', 6: 'sa', 8: 'sa'}

def build(X):
    """X: context from build_detail (helpers + charts). Returns section html."""
    inp, now = X['inp'], X['now']; T = X['T']
    P_, rec, saral_, sujhav_, caution_, table, RU = X['P_'], X['rec'], X['saral_'], X['sujhav_'], X['caution_'], X['table'], X['RU']
    d_ = X['d_']
    A = dict(name_hi=inp['name_hi'], name_en=inp['name_en'], gender=inp['gender'], c=X['c'], F=X['F'], V=X['V'])
    B = X['partner']
    for p_ in (A, B): p_['fh'], p_['fe'] = p_['name_hi'].split()[0], p_['name_en'].split()[0]
    nm = lambda p_: T(p_['fh'] + ' जी', p_['fe'])
    G = lambda i: (RU.get(i) if ok2(i) else None, ok2(i))[1]      # record rule use; True when it passes the gate
    o = ''
    av = {id(p_): p_['c'].avakahada() for p_ in (A, B)}
    # ---------------- C1 overview and the eight parts
    def moon(p_):
        a = av[id(p_)]
        return (f"{p_['fh']} जी की चंद्र राशि {SIGNS_HI[a['rashi']]} और जन्म-तारा {NAK_HI[a['nak']]} ({a['pada']}वाँ चरण) है", f"{p_['fe']}’s Moon sign is {SIGN_EN[a['rashi']]} and birth star {NAK_EN[a['nak']]} (quarter {a['pada']})")
    m1, m2 = moon(A), moon(B)
    o += P_((f'यह भाग {A["fh"]} जी और {B["fh"]} जी को एक जोड़े के रूप में देखता है। {m1[0]}; {m2[0]}।',
             f'This part looks at {A["fe"]} and {B["fe"]} as a couple. {m1[1]}; {m2[1]}.'), 'fact:engine Moon sign/star/quarter of both')
    S = None; nadi_ok = bhak_ok = False
    if A['gender'] == B['gender']:
        o += P_(('पारंपरिक गुण मिलान वर और कन्या के लिए बना है; दोनों का लिंग एक होने से अंक नहीं गिने गए। नीचे की बाक़ी बातें दोनों की कुंडली से अलग-अलग दी गई हैं।',
                 'Traditional guna matching is defined for a bride and groom; as both genders are the same, points were not counted. The other points below are read from each chart separately.'), 'MR-AK-01 (defined for bride and groom)')
    else:
        boy, girl = (A, B) if A['gender'] == 'M' else (B, A)
        b, gl = av[id(boy)], av[id(girl)]
        S = _guna.score(b, gl)
        G('MR-AK-01')
        o += P_(('उत्तर भारत में मिलान आठ हिस्सों में होता है; हर अगले हिस्से का वज़न ज़्यादा है और कुल 36 अंक होते हैं। दक्षिण भारत में दस बातों वाला अलग तरीका भी चलता है।',
                 'In North India matching is done in eight parts; each later part carries more weight, and the total is 36 points. South India also uses a different ten-factor method.'), 'MR-AK-01 + MR-AK-03')
        G('MR-AK-03')
        o += P_(('<b>कुल ' + format(S['total'], 'g') + ' / 36 अंक।</b>', '<b>Total ' + format(S['total'], 'g') + ' / 36 points.</b>'), 'fact:guna engine total')
        rec('fact:guna engine total (no band, no pass mark printed)', f'{S["total"]:g}/36')
        o += saral_(('अंक अपने आप में फ़ैसला नहीं हैं। कौन-से हिस्से मिले और कौन-से नहीं, और किन कमियों पर पुराने ग्रंथ छूट देते हैं, यह साथ में देखें।',
                     'The points by themselves are not a verdict. Look at which parts match and which do not, and where the old texts allow an exception.'), src='framing')
        rows = []; N = _guna.notes(b, gl, S)
        VR = [('Brahmin', '1st group'), ('Kshatriya', '2nd group'), ('Vaishya', '3rd group'), ('Shudra', '4th group'), ('ब्राह्मण', 'पहला वर्ग'), ('क्षत्रिय', 'दूसरा वर्ग'), ('वैश्य', 'तीसरा वर्ग'), ('शूद्र', 'चौथा वर्ग'),
              ('चतुष्पद', 'चौपाया'), ('जलचर', 'जल-जीव'), ('वनचर', 'वन-जीव'), ('sign lords', 'sign owners'), ('राशि स्वामी', 'राशि के मालिक'), ('राशीश', 'राशि के मालिक'), ('nakshatras', 'birth stars'), ('nakshatra', 'birth star'), ('नक्षत्र', 'जन्म-तारे'), ('गणना', 'गिनती')]
        def plainb(x):
            for u, w in VR: x = x.replace(u, w)
            return x
        for k, hi, en, mx in _guna.KOOTA:
            v = S[k]; (nh, ne), (wh, we), mid = KOOTA_PLAIN[k]; G(mid)
            res = ('पूरे अंक', 'full points') if v >= mx else ('कुछ अंक', 'some points') if v > 0 else ('शून्य: नीचे देखें', 'none: see below')
            rows.append([f'<b>{T(nh, ne)}</b>', f'<b>{v:g}</b> / {mx}', T(wh, we), T(plainb(N[k][0]), plainb(N[k][1])), T(*res)])
        o += table([T('हिस्सा', 'Part'), T('अंक', 'Points'), T('यह क्या देखता है', 'What it looks at'), T('आप दोनों में (वर – कन्या)', 'In you two (groom – bride)'), T('नतीजा', 'Result')], rows, 'd couple')
        rec('fact:guna engine per part; meanings MR-MEAN-* ; points MR-AK-01/MR-TARA-01/MR-YONI-01/MR-MAITRI-01/MR-GANA-02/MR-BHAKOOT-02/MR-NADI-02', ' | '.join(r[0] for r in rows))
        G('MR-VARNA-01'); G('MR-VASHYA-01')
        o += P_(('पहले दो हिस्सों (वर्ण, वश्य) में पुराने ग्रंथों में दो राय हैं: एक परंपरा राशियों को जल, अग्नि, पृथ्वी, वायु के क्रम से बाँटती है और वश्य को वर्ग से गिनती है; दूसरी परंपरा राशियों की अलग सूची रखती है। ऊपर के अंक पहली परंपरा से हैं; ये दोनों हिस्से कुल 3 अंक के हैं।',
                 'For the first two parts (Varna, Vashya) the old texts hold two views: one tradition ranks the signs as water, fire, earth, air and counts Vashya by class; another keeps a different list of signs. The points above follow the first tradition; these two parts carry only 3 points in all.'), 'two views: MR-VARNA-01 + MR-VASHYA-01')
        # ---------------- C2 gaps and what the texts say about them
        same_sign = b['rashi'] == gl['rashi']; same_star = b['nak'] == gl['nak']; same_pada = same_star and b['pada'] == gl['pada']
        mt5 = S['maitri'] >= 5          # same owner or mutual friends
        exc = None
        if same_sign and not same_star: exc = ('दोनों की चंद्र राशि एक है पर जन्म-तारे अलग हैं', 'both Moons are in the same sign but in different birth stars')
        elif same_star and not same_sign: exc = ('जन्म-तारा एक है पर चंद्र राशियाँ अलग हैं', 'the birth star is the same but the Moon signs differ')
        elif same_star and not same_pada: exc = ('जन्म-तारा एक है पर उसका चरण अलग है', 'the birth star is the same but its quarter differs')
        gaps = []
        if S['nadi'] == 0:
            G('MR-NADI-02'); G('MR-MEAN-NADI')
            t_ = ('<b>नाड़ी:</b> दोनों के जन्म-तारे एक ही समूह में हैं, इसलिए इस हिस्से में अंक नहीं मिले। पुराने ग्रंथ इस हिस्से को सबसे ज़्यादा वज़न देते हैं और इसे परिवार और सेहत से जोड़ते हैं, इसलिए इसे ध्यान से देखा जाता है।',
                  '<b>Nadi:</b> both birth stars fall in the same group, so this part gets no points. The old texts give this part the most weight and link it with family and health, so it is looked at carefully.')
            if exc and G('MR-NADI-05'):
                t_ = (t_[0] + f' पर यहाँ {exc[0]}; कई पुराने ग्रंथों के अनुसार ऐसे में यह कमी नहीं गिनी जाती।', t_[1] + f' But here {exc[1]}; according to several old texts, the gap is not counted in such a case.'); nadi_ok = True
            elif same_pada:
                G('MR-NADI-06')
                t_ = (t_[0] + ' दोनों का जन्म-तारा और चरण एक ही है; इस पर पुराने ग्रंथों में दो राय हैं: एक के अनुसार एक ही जन्म-तारे में यह कमी नहीं बनती, दूसरी के अनुसार तभी छूट है जब चरण या राशि अलग हो।',
                      t_[1] + ' Both share the same birth star and quarter; the old texts hold two views here: one says the gap does not arise within the same birth star, the other allows the exception only when the quarter or sign differs.')
            G('MR-NADI-03')
            t_ = (t_[0] + ' यह किस पर ज़्यादा असर करती है, इस पर ग्रंथ एक राय नहीं रखते; यह पत्रिका किसी एक व्यक्ति पर बात नहीं डालती।', t_[1] + ' The texts do not agree on whom it concerns more; this report does not put it on either person.')
            gaps.append((t_, 'MR-NADI-02 + MR-MEAN-NADI + MR-NADI-05 / two views MR-NADI-06, MR-NADI-03'))
        if S['bhakoot'] == 0:
            G('MR-BHAKOOT-01'); G('MR-MEAN-BHAKOOT')
            dd = (gl['rashi'] - b['rashi']) % 12 + 1; kind = DIST.get(dd, '')
            pair = {'dw': ('दूसरी-बारहवीं', '2nd/12th'), 'np': ('पाँचवीं-नौवीं', '5th/9th'), 'sa': ('छठी-आठवीं', '6th/8th')}.get(kind, ('', ''))
            t_ = (f'<b>भकूट:</b> दोनों चंद्र राशियाँ एक-दूसरे से {pair[0]} दूरी पर हैं, जिसे पुराने ग्रंथ कम अनुकूल मानते हैं; इसलिए इस हिस्से में अंक नहीं मिले। एक परंपरा इस दूरी को दिशा के हिसाब से भी पढ़ती है।',
                  f'<b>Bhakoot:</b> the two Moon signs are at a {pair[1]} distance from each other, which the old texts treat as less favourable; so this part gets no points. One tradition also reads this distance by direction.')
            if mt5 and G('MR-BHAKOOT-03'):
                if S['nadi'] == 8 and kind != 'sa':
                    bhak_ok = True
                    t_ = (t_[0] + ' दोनों राशियों के मालिक एक हैं या आपस में दोस्त हैं, और नाड़ी साफ़ है; पुराने ग्रंथों के अनुसार ऐसे में यह कमी नहीं गिनी जाती।', t_[1] + ' The owners of the two signs are the same or friends, and Nadi is clear; according to the old texts the gap is not counted in such a case.')
                elif S['nadi'] == 8:
                    t_ = (t_[0] + ' दोनों राशियों के मालिक एक हैं या दोस्त हैं और नाड़ी साफ़ है। इस पर दो राय हैं: एक के अनुसार ऐसे में यह कमी नहीं गिनी जाती, दूसरी के अनुसार छठी-आठवीं दूरी में यह छूट नहीं मिलती।',
                          t_[1] + ' The owners of the two signs are the same or friends and Nadi is clear. There are two views: one says the gap is not counted then; the other says this exception does not apply to the 6th/8th distance.')
                else:
                    t_ = (t_[0] + ' दोनों राशियों के मालिक दोस्त हैं, पर पुराने ग्रंथ यह छूट तभी देते हैं जब नाड़ी साफ़ हो, जो यहाँ नहीं है।', t_[1] + ' The owners of the two signs are friends, but the old texts give this exception only when Nadi is clear, which it is not here.')
            gaps.append((t_, 'MR-BHAKOOT-01 + MR-MEAN-BHAKOOT + MR-BHAKOOT-03 (two views: Narada not for 6/8)'))
        if S['gana'] <= 1:
            G('MR-GANA-02'); G('MR-MEAN-GANA')
            t_ = ('<b>गण:</b> दोनों के स्वभाव-वर्ग बहुत अलग हैं; पुराने ग्रंथ ऐसे में स्वभाव के टकराव से बचने की सलाह देते हैं।', '<b>Gana:</b> the two temperament groups are very different; the old texts advise care about clashes of temperament here.')
            if (mt5 and G('MR-GANA-03')) or (exc and G('MR-NADI-05')):
                t_ = (t_[0] + ' पर ' + ('दोनों राशियों के मालिक एक हैं या दोस्त हैं' if mt5 else exc[0]) + '; पुराने ग्रंथों के अनुसार ऐसे में यह कमी नहीं गिनी जाती।', t_[1] + ' But ' + ('the owners of the two signs are the same or friends' if mt5 else exc[1]) + '; according to the old texts the gap is not counted in such a case.')
            gaps.append((t_, 'MR-GANA-02 + MR-MEAN-GANA + MR-GANA-03 / MR-NADI-05'))
        o += f'<h3 class="s">{T("कम अंक वाले हिस्से और उनकी छूट", "Low parts and their exceptions")}</h3>'
        if gaps:
            for t_, src in gaps: o += P_(t_, src)
        else:
            o += P_(('नाड़ी, भकूट और गण, इन तीनों भारी हिस्सों में कोई कमी नहीं है।', 'There is no gap in the three heavy parts: Nadi, Bhakoot and Gana.'), 'fact:guna engine')
        lows = [k for k in ('varna', 'vashya', 'tara', 'yoni', 'maitri') if S[k] == 0]
        if lows:
            o += P_((f'इन हल्के हिस्सों में भी अंक नहीं मिले: {", ".join(KOOTA_PLAIN[k][0][0] for k in lows)}। इनका अर्थ ऊपर तालिका में है; यहाँ आपसी बातचीत और धीरज से काम लें।',
                     f'These lighter parts also get no points: {", ".join(KOOTA_PLAIN[k][0][1] for k in lows)}. Their meaning is in the table above; use talk and patience here.'), 'fact:guna engine + MR-MEAN-*')
    # ---------------- C3 Manglik for both (Mars 1,4,7,8,12 from the rising sign)
    o += f'<h3 class="s">{T("मांगलिक विचार: दोनों के लिए", "Manglik check for both")}</h3>'
    G('MR-KUJA-01')
    o += P_(('पुराने ग्रंथ उगती राशि से पहली, चौथी, सातवीं, आठवीं या बारहवीं जगह के मंगल को “मांगलिक” कहते हैं, जब तक कोई शुभ ग्रह उसके साथ न हो या उस पर नज़र न डाले।',
             'The old texts call Mars in the 1st, 4th, 7th, 8th or 12th place from the rising sign “Manglik”, unless a gentle planet is with it or looks at it.'), 'MR-KUJA-01 (2 works)')
    mrows = []; mm = {}
    for p_ in (A, B):
        F, V = p_['F'], p_['V']; h = V.hh('Mars'); on = h in (1, 4, 7, 8, 12)
        ben = [q for q in GENTLE if V.conj('Mars', q) or h in F.aspects(q)]
        if on and ben: G('MR-KUJA-05')
        mm[id(p_)] = (on, ben)
        st = (('हाँ', 'yes') if on and not ben else ('हाँ, पर हल्का', 'yes, but lighter') if on else ('नहीं', 'no'))
        why = (f'{", ".join(P2[q] for q in ben)} मंगल के साथ है या उस पर नज़र डालता है', f'{", ".join(PL_EN[q] for q in ben)} is with Mars or looks at it') if on and ben else ('', '')
        mrows.append([f'<b>{nm(p_)}</b>', T(f'{ORD_HI[h-1]} जगह', f'{ORD_EN[h-1]} place'), T(*st), T(*why) if why[0] else '–'])
    o += table([T('नाम', 'Name'), T('मंगल कहाँ', 'Where Mars is'), T('मांगलिक', 'Manglik'), T('हल्का करने वाली बात', 'Lightening factor')], mrows, 'd')
    rec('fact:engine Mars house from rising sign; MR-KUJA-01, MR-KUJA-05 (gentle planet with/aspecting Mars)', ' | '.join(str(r[1:]) for r in mrows))
    a_on, b_on = mm[id(A)][0], mm[id(B)][0]
    if a_on and b_on:
        G('MR-KUJA-04')
        o += P_(('दोनों कुंडलियों में मंगल ऐसी जगह है। पुराने ग्रंथों के अनुसार जब दोनों में ऐसा मंगल हो, तो यह बात लागू नहीं होती।', 'Mars is in such a place in both charts. According to the old texts, when both have such a Mars, this does not apply.'), 'MR-KUJA-04 (2 works)')
    elif a_on or b_on:
        o += P_(('मंगल की यह स्थिति एक कुंडली में है और दूसरी में नहीं। ऊपर की हल्का करने वाली बात देखें, और फ़ैसले से पहले दोनों पूरी कुंडलियाँ किसी योग्य ज्योतिषी को साथ दिखाएँ।',
                 'This position of Mars is in one chart and not the other. See the lightening factor above, and show both full charts together to a qualified astrologer before deciding.'), 'MR-KUJA-01/05 (no sourced cancellation applies) + consult line')
    else:
        o += P_(('दोनों कुंडलियों में मंगल इन जगहों में नहीं है।', 'In neither chart is Mars in these places.'), 'MR-KUJA-01 + fact:engine')
    o += P_(('एक दूसरी, क्षेत्रीय राय पहली की जगह दूसरी जगह गिनती है और चंद्रमा व शुक्र से भी गिनती करती है; यह पत्रिका पुरानी सूची मानती है।', 'A second, regional view counts the 2nd place instead of the 1st and also counts from the Moon and Venus; this report follows the older list.'), 'two views: MANGLIK-DEF view B (modern work: 2nd,4th,7th,8th,12th from rising sign or Moon; not applied)')
    o += caution_(('“मांगलिक” से डरने की ज़रूरत नहीं है। यह केवल ध्यान से मिलान करने का इशारा है, किसी नुक़सान की भविष्यवाणी नहीं।', '“Manglik” is nothing to fear. It is only a sign to match carefully, not a prediction of harm.'))
    # ---------------- C3b both charts side by side
    from ..heads import chart_items_std
    from ..render_pdf import north_chart_std
    def ch(p_, n):
        b_, it_ = chart_items_std(p_['c'], n, 'Asc', markers=False); return north_chart_std(b_, it_, 300, 300, fs=16, numfs=12)
    G('MR-D9-01')
    o += f'<h3 class="s">{T("दोनों की कुंडलियाँ", "Both charts")}</h3>'
    o += P_(('पुराने ग्रंथ जीवनसाथी की बातें जन्म-कुंडली के साथ उसके नौ हिस्सों वाले सहायक चार्ट से भी देखते हैं; दोनों के दोनों चार्ट नीचे हैं।', 'The old texts also read matters of the spouse from the supporting nine-part chart of the birth chart; both charts of each of you are below.'), 'MR-D9-01 (3 works)')
    o += (f'<div class="kv cpl"><div><div class="kvh">{T(A["fh"] + " जी: जन्म कुंडली", A["fe"] + ": birth chart")}</div>{ch(A, 1)}</div>'
          f'<div><div class="kvh">{T(B["fh"] + " जी: जन्म कुंडली", B["fe"] + ": birth chart")}</div>{ch(B, 1)}</div>'
          f'<div><div class="kvh">{T(A["fh"] + " जी: सहायक चार्ट", A["fe"] + ": supporting chart")}</div>{ch(A, 9)}</div>'
          f'<div><div class="kvh">{T(B["fh"] + " जी: सहायक चार्ट", B["fe"] + ": supporting chart")}</div>{ch(B, 9)}</div></div>')
    rec('fact:engine D1 + D9 charts of both; MR-D9-01', 'charts of both')
    # ---------------- C4 marriage indicators in each chart
    o += f'<h3 class="s">{T("शादी से जुड़ी बातें: दोनों की कुंडली में", "Marriage indicators in each chart")}</h3>'
    G('MR-H7-01'); G('MR-H7-02')
    o += P_(('पुराने ग्रंथ शादी और जीवनसाथी को सातवीं जगह से देखते हैं, और शुक्र को स्त्री और पुरुष दोनों के लिए शादी के सुख का सूचक मानते हैं।', 'The old texts read marriage and the spouse from the 7th place, and treat Venus as the indicator of married happiness for both women and men.'), 'MR-H7-01 + MR-H7-02')
    cards = ''
    for p_ in (A, B):
        F, V, c = p_['F'], p_['V'], p_['c']
        l7 = V.lord(7); h7 = V.hh(l7); dg = V.dig(l7); li = []
        li.append((f'सातवीं जगह का मालिक {P2[l7]} {ORD_HI[h7-1]} जगह में है।', f'The owner of the 7th place, {PL_EN[l7]}, is in the {ORD_EN[h7-1]} place.', 'fact:engine'))
        withg = [q for q in GENTLE if q != l7 and (V.conj(l7, q) or h7 in F.aspects(q))]
        withh = [q for q in HARSH if q != l7 and V.conj(l7, q)]
        strong = dg in ('exalted', 'own', 'moolatrikona') or bool(withg)
        weak = h7 in (6, 8, 12) or dg in ('debilitated', 'enemy', 'great enemy') or bool(withh)
        if h7 == 7 and G('MR-H7-05'):
            li.append(('पुराने ग्रंथों के अनुसार सातवीं जगह के मालिक का अपनी ही जगह में होना अच्छे जीवनसाथी और शादी के सुख का इशारा है।', 'According to the old texts, the owner of the 7th place sitting in that place itself points to a good spouse and happiness in marriage.', 'MR-H7-05'))
        if h7 == 5:
            G('MR-H7-06')
            li.append(('सातवीं जगह का मालिक पाँचवीं जगह में हो, इस पर पुराने ग्रंथों में दो राय हैं: एक इसे मान और सुख वाला कहता है, दूसरा परिवार के मामलों में ज़्यादा ध्यान रखने की बात कहता है।', 'On the owner of the 7th place sitting in the 5th, the old texts hold two views: one calls it honourable and happy, the other asks for more care in family matters.', 'two views: MR-H7-06'))
        if strong and not weak and G('MR-H7-03'):
            li.append(('यह मालिक ग्रह मज़बूत है' + (f' ({", ".join(P2[q] for q in withg)} का साथ या नज़र)' if withg else '') + '; पुराने ग्रंथ इसे शादी के सुख में सहारा मानते हैं।',
                       'This owner planet is strong' + (f' (with or seen by {", ".join(PL_EN[q] for q in withg)})' if withg else '') + '; the old texts treat this as support for happiness in marriage.', 'MR-H7-03'))
        elif weak and G('MR-H7-04'):
            li.append(('यह मालिक ग्रह कुछ दबाव में है; ऐसा माना जाता है कि ऐसे में शादीशुदा जीवन में आपसी समझ और धीरज पर ज़्यादा ध्यान देना पड़ता है।', 'This owner planet is under some strain; it is believed that married life then needs more attention to understanding and patience.', 'MR-H7-04 (soften)'))
        occ = [q for q in PL if V.hh(q) == 7]
        if occ:
            li.append((f'सातवीं जगह में {", ".join(P2[q] for q in occ)} है।', f'{", ".join(PL_EN[q] for q in occ)} {"are" if len(occ) > 1 else "is"} in the 7th place.', 'fact:engine'))
        g7 = [q for q in GENTLE if (V.hh(q) == 7 or 7 in F.aspects(q)) and not (set(F.owns(q)) & {6, 8, 12})]
        h7s = [q for q in HARSH if V.hh(q) == 7 and 7 not in F.owns(q)]
        if (g7 or h7s) and G('MR-H7-07'):
            if g7: li.append((f'{", ".join(P2[q] for q in g7)} सातवीं जगह में है या उस पर नज़र डालता है; पुराने ग्रंथ इसे शादीशुदा जीवन के लिए मददगार मानते हैं।', f'{", ".join(PL_EN[q] for q in g7)} is in the 7th place or looks at it; the old texts treat this as helpful for married life.', 'MR-H7-07'))
            if h7s: li.append((f'{", ".join(P2[q] for q in h7s)} सातवीं जगह में है; ऐसा माना जाता है कि यह शादीशुदा जीवन में धीरज माँगता है।', f'{", ".join(PL_EN[q] for q in h7s)} is in the 7th place; it is believed that this asks for patience in married life.', 'MR-H7-07 (soft)'))
        hv = V.hh('Venus'); vbad = [q for q in HARSH if V.conj('Venus', q)]
        li.append((f'शुक्र {ORD_HI[hv-1]} जगह में है।', f'Venus is in the {ORD_EN[hv-1]} place.', 'fact:engine + MR-H7-02'))
        if vbad and G('MR-H7-08'):
            li.append((f'शुक्र के साथ {", ".join(P2[q] for q in vbad)} है; ऐसा माना जाता है कि यह शादीशुदा जीवन में कुछ खिंचाव ला सकता है, इसलिए आपसी बातचीत खुली रखें।', f'{", ".join(PL_EN[q] for q in vbad)} is with Venus; it is believed this can bring some strain to married life, so keep communication open.', 'MR-H7-08 (soften)'))
        card = f'<div class="plaincard"><h4>{nm(p_)}</h4><ul class="plain tight">' + ''.join(f'<li>{T(x[0], x[1])}</li>' for x in li) + '</ul></div>'
        rec(' + '.join(sorted({x[2] for x in li})) + (' (partner chart)' if p_ is B else ''), ' | '.join(x[1] for x in li))
        cards += card
    o += '<div class="cardlist">' + cards + '</div>'
    # ---------------- C5 timing together (next 5 years)
    o += f'<h3 class="s">{T("आने वाले 5 साल: दोनों का समय साथ में", "Next 5 years: both timelines together")}</h3>'
    end5 = now + dt.timedelta(days=int(365.25 * 5))
    G('MR-TIME-01')
    o += P_(('पुराने ग्रंथों के अनुसार शादी की बातें अक्सर उन छोटे समयों में आगे बढ़ती हैं जिनका ग्रह सातवीं जगह का मालिक हो, उसमें बैठा हो, उस पर नज़र डालता हो, या शुक्र हो। नीचे दोनों के ऐसे समय हैं, और शनि की साढ़ेसाती भी, जो धीरज माँगती है। यह केवल दिशा है, कोई तय घटना नहीं।',
             'According to the old texts, marriage matters often move in the sub-periods of a planet that owns the 7th place, sits in it, looks at it, or is Venus. Below are such periods for both of you, and also Saturn’s Sade Sati, which asks for patience. This shows direction only, not a fixed event.'), 'MR-TIME-01 + SADE (single-person research, 2+ works)')
    rows = []
    for p_ in (A, B):
        F, V = p_['F'], p_['V']; act = []
        for k in sorted(F.ads_between(now, end5), key=lambda k: F.T[k][0]):
            q = k[1]
            if V.hh(q) == 7 or 7 in F.owns(q) or q == 'Venus' or (q in F.P and 7 in F.aspects(q)):
                a0, a1 = F.T[k]; act.append((f'{P2[k[0]]}–{P2[q]} ({d_(max(a0, now))} – {d_(a1)})', f'{PL_EN[k[0]]}–{PL_EN[q]} ({d_(max(a0, now))} – {d_(a1)})'))
        ss = F.saturn_status(); sp = [x for x in ss.get('spans', []) if x[1] >= now and x[0] <= end5] if ss.get('spans') else []
        sad = ('; '.join(f'{d_(max(x[0], now))} – {d_(x[1])}' for x in sp) or 'नहीं', '; '.join(f'{d_(max(x[0], now))} – {d_(x[1])}' for x in sp) or 'none')
        rows.append([f'<b>{nm(p_)}</b>', T('<br>'.join(x[0] for x in act) or 'इन 5 सालों में ऐसा कोई छोटा समय नहीं', '<br>'.join(x[1] for x in act) or 'no such sub-period in these 5 years'), T(*sad)])
    o += table([T('नाम', 'Name'), T('रिश्ते के लिए सक्रिय छोटे समय', 'Sub-periods active for relationships'), T('साढ़ेसाती', 'Sade Sati')], rows, 'd couple')
    rec('fact:engine sub-periods (MR-TIME-01 selection) + Saturn spans', ' | '.join(str(r[1:]) for r in rows))
    o += sujhav_(('जब दोनों में से किसी की साढ़ेसाती चल रही हो, तो बड़े फ़ैसले साथ बैठकर और बिना जल्दबाज़ी के लें।', 'When either of you is in Sade Sati, take big decisions together and without haste.'), src='framing (patience advice)')
    # ---------------- C6 simple steps together (sourced remedies only; no gems, no symbolic rites)
    o += f'<h3 class="s">{T("मिलकर करने वाले आसान उपाय", "Simple steps to take together")}</h3>'
    G('MR-REM-03')
    o += P_(('पुराने ग्रंथों में उपाय भक्ति और भलाई के काम हैं: प्रार्थना, मंत्र का जाप और दान।', 'In the old texts, remedies are acts of devotion and kindness: prayer, chanting and charity.'), 'MR-REM-03')
    items = [(('रोज़ थोड़ी देर बिना फ़ोन के आपस में बात करें; बड़ों का आशीर्वाद लें।', 'Talk with each other daily for a while without phones; take the blessings of elders.'), 'framing (conduct)')]
    afflicted = []
    if a_on or b_on: afflicted.append('Mars')
    for p_ in (A, B):
        l7 = p_['V'].lord(7)
        if p_['V'].hh(l7) in (6, 8, 12) or p_['V'].dig(l7) == 'debilitated': afflicted.append(l7)
    afflicted = list(dict.fromkeys(afflicted))
    if afflicted and G('MR-REM-02'):
        items.append(((f'जिस ग्रह पर ध्यान चाहिए ({", ".join(P2[q] for q in afflicted)}), उसकी पूजा और प्रार्थना अपनी पारिवारिक परंपरा के अनुसार करें।', f'Worship and pray for the planet that needs attention ({", ".join(PL_EN[q] for q in afflicted)}), following your family tradition.'), 'MR-REM-02'))
    if S is not None and ((S['nadi'] == 0 and not nadi_ok) or (S['bhakoot'] == 0 and not bhak_ok)) and G('MR-REM-01'):
        items.append((('पुराने ग्रंथ मिलान की कमी के लिए शादी से पहले दान की सलाह देते हैं: अपनी हैसियत के हिसाब से अन्न या कपड़े का दान करें।', 'For a gap in matching, the old texts advise charity before the marriage: give food or clothes as per your means.'), 'MR-REM-01 (soften)'))
    o += '<ul class="plain">' + ''.join(f'<li>{T(*x[0])}</li>' for x in items) + '</ul>'
    rec(' + '.join(x[1] for x in items), ' | '.join(x[0][1] for x in items))
    o += caution_(('इस भाग में शादी, संतान, सेहत या पैसे की कोई गारंटी नहीं दी जाती। कोई महँगी पूजा या रत्न ज़रूरी नहीं है। आख़िरी फ़ैसला दोनों परिवारों की समझ से लें, और चाहें तो किसी योग्य ज्योतिषी से दोनों कुंडलियाँ साथ दिखाएँ।',
                   'This part gives no guarantee about marriage, children, health or money. No expensive ritual or gemstone is needed. Make the final decision with the understanding of both families, and if you wish, show both charts together to a qualified astrologer.'))
    return o
