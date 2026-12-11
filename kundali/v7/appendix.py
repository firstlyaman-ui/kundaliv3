"""Appendix-style HTML for the V7 Life Book technical tables (phone-readable)."""
from __future__ import annotations

from ..engine import NAK, NAK_HI, SIGNS_HI, PL_HI
from ..lex import SIGN_EN, MON_EN
from .tech import (
    html_table, appendix_css, season_label, HOUSE_EN, HOUSE_HI, house_blurb,
    CHAPTER_PRACTICE, _DIG_HI, current_saturn_flags,
)

MON_HI = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून",
          "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]


def _pl(lg, p):
    return lg.t(PL_HI.get(p, p), p)


def _sg(lg, i):
    return lg.t(SIGNS_HI[i], SIGN_EN[i])


def _d(lg, d, continues=False):
    if continues:
        return lg.t(f"{MON_HI[d.month-1]} {d.year} से जारी", f"from {MON_EN[d.month-1][:3]} {d.year}, continues")
    return lg.t(f"{MON_HI[d.month-1]} {d.year}", f"{MON_EN[d.month-1][:3]} {d.year}")


def render_appendix(lg, tech, now, birth, ythis, L='en'):
    T, P = lg.t, lg.p
    if not tech:
        return ""
    bits = [f'<div class="prose"><p>{P("नीचे की तालिकाएँ सहायक परिशिष्ट हैं। कहानी के अध्याय गद्य में ही रहते हैं। तालिकाएँ फ़ोन पर पढ़ी जा सकें, इसके लिए यदि ज़रूरी हो तो तालिका के अंदर क्षैतिज स्क्रॉल है, पूरे पृष्ठ का नहीं।", "The tables below are a supporting appendix. The story chapters stay in prose. On a phone the table itself may scroll sideways if needed; the page does not.")}</p></div>']

    _jlinks = [
        ("planets", T("ग्रह", "Planets")),
        ("yogas", T("योग", "Yogas")),
        ("houses", T("12 भाव", "Houses")),
        ("dashatable", T("दशा", "Dashas")),
        ("transits", T("गोचर", "Transits")),
        ("shadbala", T("षड्बल", "Strength")),
        ("avastha", T("अवस्था", "Avasthas")),
        ("sadesati", T("साढ़ेसाती", "Saturn Cycles")),
        ("jaimini", T("जैमिनी", "Jaimini")),
        ("charadasha", T("चर दशा", "Chara Dasha")),
        ("kpsub", T("केपी", "KP Sub-Lords")),
        ("shodash", T("D1–D60", "D1–D60")),
        ("varsha", T("वर्षफल", "Year Chart")),
    ]
    bits.append(
        '<style>.appx-nav{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 12px;padding:8px 10px;background:#fbf7ee;border:1px solid #e2d5bc;border-radius:8px}'
        '.appx-nav a{font-size:12px;font-weight:700;color:#5E1224;text-decoration:none;padding:4px 9px;border-radius:999px;background:#fff;border:1px solid #e2d5bc}'
        '.appx-nav a:hover{background:#5E1224;color:#fff}@media print{.appx-nav{display:none!important}}</style>'
        '<nav class="appx-nav" aria-label="Appendix quick jump">'
        + "".join(f'<a href="#{k}">{lbl}</a>' for k, lbl in _jlinks)
        + '</nav>'
    )

    # Planet table
    headers = [
        T("ग्रह", "Planet"), T("राशि", "Sign"), T("भाव", "House"),
        T("नक्षत्र-चरण", "Nak. pada"), T("स्थिति", "Dignity"),
        T("अन्य", "Notes"), T("नवांश / D9", "D9"),
    ]
    rows = []
    for r in tech.get("planets") or []:
        notes = []
        if r["retro"]:
            notes.append(T("वक्री", "Rx"))
        if r["combust"]:
            notes.append(T("अस्त", "combust"))
        rows.append([
            _pl(lg, r["planet"]),
            _sg(lg, r["sign"]),
            str(r["house"]),
            f"{lg.t(NAK_HI[r['nak']], NAK[r['nak']])}-{r['pada']}",
            lg.t(_DIG_HI.get(r["dignity"], r["dignity"]), r["dignity"]),
            ", ".join(notes) or "—",
            _sg(lg, r["navamsa"]),
        ])
    bits.append(f'<h3 class="s" id="planets">{T("ग्रह तालिका", "Planet table")}</h3>')
    bits.append(html_table(headers, rows))

    # Yogas
    bits.append(f'<h3 class="s" id="yogas">{T("योग", "Yogas")}</h3>')
    yogas = tech.get("yogas") or []
    if not yogas:
        bits.append(f'<p>{P("इस जन्म-कुंडली में जाँचे गए शास्त्रीय योग (पंच महापुरुष, गजकेसरी, राजा/धन, नीचभंग) स्पष्ट रूप से नहीं दिखे। योगों की सूची सीमित और शर्तों पर आधारित है।", "None of the named yogas we check for — Pancha Mahapurusha, Gajakesari, Raja and Dhana yogas, and Neecha Bhanga — showed clearly in this birth chart. The list is limited and condition-based.")}</p>')
    else:
        yrows = []
        for y in yogas:
            yrows.append([_x(y.get("name") or y["id"]), _x((y.get("desc") or "")[:240])])
        bits.append(html_table([T("योग", "Yoga"), T("संकेत", "Indication")], yrows))
        bits.append(f'<p class="lb-d">{P("ये योग प्रवृत्तियाँ हैं, प्रमाण पत्र नहीं। इन्हें दैव के संकेत की तरह पढ़ें, जिन्हें पुरुषार्थ से आकार दिया जा सकता है।", "These yogas are tendencies, not certificates. Read them as indications of fate (daiva) that effort (purushakara) can shape.")}</p>')

    # 12 houses
    bits.append(f'<h3 class="s" id="houses">{T("बारह भाव", "The twelve houses")}</h3>')
    hrows = []
    for row in tech.get("houses") or []:
        hi, en = house_blurb(row["house"], row)
        hrows.append([str(row["house"]), _sg(lg, row["sign"]), _pl(lg, row["lord"]),
                      str(row["lord_house"]), P(hi, en)])
    bits.append(html_table([T("भाव", "House"), T("राशि", "Sign"), T("स्वामी", "Lord"),
                            T("स्वामी-भाव", "Lord in"), T("संक्षिप्त पढ़त", "A short reading")], hrows))

    # Full dasha table — MD first as a compact list, then ADs of current + upcoming MD
    bits.append(f'<h3 class="s" id="dashatable">{T("दशा तालिका", "Dasha table")}</h3>')
    bits.append(f'<p>{P("महादशा और अंतर्दशा की तिथियाँ नीचे हैं। अंतिम महादशा ‘समाप्त’ नहीं, ‘जारी’ लिखी गई है।", "Mahadasha and antardasha dates are below. The last mahadasha is written as continuing, not as ending.")}</p>')
    md_rows, ad_rows = [], []
    for r in tech.get("dasha") or []:
        lords = r["lords"]
        label = "–".join(_pl(lg, x) for x in lords)
        when = (_d(lg, r["start"]) + " – " + lg.t("जारी", "continues")) if r.get("continues") else (_d(lg, r["start"]) + " – " + _d(lg, r["end"]))
        mark = T("अब", "now") if r.get("current") else ""
        if r["level"] == "MD":
            md_rows.append([label, when, mark])
        else:
            ad_rows.append([label, when, mark])
    bits.append(html_table([T("महादशा", "Mahadasha"), T("अवधि", "Dates"), ""], md_rows))
    bits.append(f'<h3 class="s">{T("अंतर्दशाएँ", "Antardashas")}</h3>')
    bits.append(html_table([T("अंतर्दशा", "Antardasha"), T("अवधि", "Dates"), ""], ad_rows))

    ads = tech.get("ads") or []
    if ads:
        bits.append(f'<h3 class="s" id="adread">{T("वर्तमान और अगली तीन अंतर्दशाएँ", "The current and next three antardashas")}</h3>')
        for a in ads:
            hs = a["houses"]
            from .tech import _ord as _ordn
            hs_en = ", ".join(f"{_ordn(h)} ({HOUSE_EN[h]})" for h in hs) if hs else "no house lordship in this chart"
            hs_hi = ", ".join(f"{h}वें ({HOUSE_HI[h]})" for h in hs) if hs else "इस कुंडली में भाव-स्वामित्व नहीं"
            hi_s, en_s = season_label(a["start"], a["end"])
            now_l = T(" (चल रही)", " (current)") if a.get("current") else ""
            bits.append(
                f'<p><b>{_pl(lg, a["md"])}–{_pl(lg, a["ad"])}{now_l}</b> · {T(hi_s, en_s)}. '
                f'{P("यह ग्रह जिन भावों का स्वामी है: " + hs_hi + "। उसे उन्हीं क्षेत्रों के समय के रूप में पढ़ें।", "This planet rules: " + hs_en + ". Read the period through those areas of life.")}</p>'
            )

    # Transit timeline
    tr = tech.get("transits") or {}
    bits.append(f'<h3 class="s" id="transits">{T("शनि और गुरु की चाल", "Saturn and Jupiter transits")}</h3>')
    bits.append(f'<p>{P("साढ़े साती के साथ अष्टम शनि, कण्टक शनि (चंद्र से 4, 7, 10) और शनि-वापसी भी दिखाई गई है। ये अवधि प्रवृत्तियाँ हैं, दंड नहीं।", "Alongside Sade Sati, Ashtama Shani, Kantaka Shani (4th, 7th and 10th from the Moon) and the Saturn return are shown. These are tendencies, not punishments.")}</p>')

    def per_rows(items, label_hi, label_en):
        rows = []
        for r in items or []:
            hi_s, en_s = season_label(r["start"], r.get("end") or r["start"])
            flag = T("अब", "now") if r.get("current") else (T("बीता", "past") if r.get("past") else T("आगे", "ahead"))
            extra = ""
            if r.get("age") is not None:
                extra = f" · {T('आयु', 'age')} {r['age']}"
            rows.append([T(label_hi, label_en), T(hi_s, en_s) + extra, flag])
        return rows

    trows = []
    trows += per_rows(tr.get("sade"), "साढ़े साती", "Sade Sati")
    trows += per_rows(tr.get("ashtama"), "अष्टम शनि", "Ashtama Shani")
    trows += per_rows(tr.get("kantaka"), "कण्टक शनि", "Kantaka Shani")
    trows += per_rows(tr.get("returns"), "शनि-वापसी", "Saturn return")
    bits.append(html_table([T("चरण", "Phase"), T("अवधि", "Dates"), T("स्थिति", "When")], trows))

    # SAV months
    sm = tech.get("sav_months") or []
    if sm:
        bits.append(f'<h3 class="s" id="sav">{T("अष्टकवर्ग बिंदु — मासिक गोचर", "Ashtakavarga bindus for transit months")}</h3>')
        bits.append(f'<p>{P("हर महीने गोचर गुरु और शनि की राशि के सावित्री (SAV) बिंदु। 28 के आसपास औसत माना जाता है; अधिक बिंदु उस राशि में गोचर को अधिक सहायक मानने की प्रथा है।", "Each month shows the Sarvāshtakavarga (SAV) bindus of the signs occupied by transiting Jupiter and Saturn. About 28 is the usual average; more bindus are traditionally read as a more supportive transit in that sign.")}</p>')
        srows = []
        for r in sm:
            srows.append([
                T(f"{MON_HI[r['when'].month-1]} {r['when'].year}", f"{MON_EN[r['when'].month-1][:3]} {r['when'].year}"),
                f"{_sg(lg, r['j_sign'])} · {r['j_bindu']}",
                f"{_sg(lg, r['s_sign'])} · {r['s_bindu']}",
            ])
        bits.append(html_table([T("माह", "Month"), T("गुरु (राशि · बिंदु)", "Jupiter (sign · bindus)"),
                                T("शनि (राशि · बिंदु)", "Saturn (sign · bindus)")], srows))

    # Shadbala & Bhavabala (6-fold planetary strength & house strength)
    sb = tech.get("shadbala") or {}
    if sb.get("planets"):
        bits.append(f'<h3 class="s" id="shadbala">{T("षड्बल और भावबल — ग्रह व भाव शक्ति", "Shadbala &amp; Bhavabala — Planet &amp; House Strength")}</h3>')
        bits.append(f'<p>{P("षड्बल छह स्रोतों से ग्रह की कुल शक्ति को ‘रूप’ (Rupas) में मापता है; अनुपात 1.0 या अधिक होना अच्छी क्षमता दिखाता है।", "Shadbala measures six classical sources of planetary strength in Rupas; a ratio of 1.0 or higher shows solid natural backing.")}</p>')
        sb_rows = [[_pl(lg, r["planet"]), f'{r["rupa"]:.2f}', f'{r["ratio"]:.2f}'] for r in sb["planets"]]
        bits.append(html_table([T("ग्रह", "Planet"), T("षड्बल (रूप)", "Shadbala (Rupas)"), T("अनुपात", "Ratio")], sb_rows))
    if sb.get("houses"):
        hb_rows = [[T(f"भाव {r['house']}", f"House {r['house']}"), f'{r["rupa"]:.2f}'] for r in sb["houses"]]
        bits.append(html_table([T("भाव", "House"), T("भावबल (रूप)", "Bhavabala (Rupas)")], hb_rows))

    # Planetary Avasthas (Baladi, Jagradadi, Deeptadi)
    avs = tech.get("avasthas") or []
    if avs:
        bits.append(f'<h3 class="s" id="avastha">{T("ग्रह अवस्थाएँ (बालादि, जाग्रतादि, दीप्तादि)", "Planetary Avasthas (Maturity &amp; Wakefulness)")}</h3>')
        bits.append(f'<p>{P("अवस्था बताती है कि कोई ग्रह अपने परिणाम कितनी सक्रियता से देता है — युवा और जाग्रत अवस्था सबसे स्पष्ट होती है।", "Avasthas show how actively a planet expresses its themes — Yuva (prime) and Jagrat (awake) act most directly.")}</p>')
        av_rows = [[_pl(lg, a["planet"]), T(a["baladi_hi"], a["baladi_en"]), T(a["jagrat_hi"], a["jagrat_en"]), T(a["deepta_hi"], a["deepta_en"])] for a in avs]
        bits.append(html_table([T("ग्रह", "Planet"), T("बालादि", "Baladi"), T("जाग्रतादि", "Jagradadi"), T("दीप्तादि", "Deeptadi")], av_rows))

    # Lifetime Saturn Discipline Cycles (Sade Sati & Dhaiya)
    ss = tech.get("sade_sati") or []
    if ss:
        bits.append(f'<h3 class="s" id="sadesati">{T("शनि अनुशासन चक्र (साढ़ेसाती और ढैया)", "Saturn Discipline Cycles (Sade Sati &amp; Dhaiya)")}</h3>')
        bits.append(f'<p>{P("शनि के ये चक्र जीवन में धैर्य, ज़िम्मेदारी और लंबे समय के सुधार का समय होते हैं — ये डर का विषय नहीं हैं।", "These Saturn cycles are periods of patience, restructuring, and steady discipline — not a reason for fear.")}</p>')
        ss_rows = []
        for r in ss:
            tag = f" <b>({T('वर्तमान', 'Current')})</b>" if r.get("active") else ""
            ss_rows.append([T(r["kind_hi"], r["kind_en"]) + tag, _sg(lg, r["sign"]), _d(lg, r["start"]) + " – " + _d(lg, r["end"])])
        bits.append(html_table([T("चक्र", "Cycle"), T("शनि राशि", "Saturn Sign"), T("अवधि", "Dates")], ss_rows))

    # Jaimini Chara Karakas, Karakamsha & Arudha Lagna
    jm = tech.get("jaimini") or {}
    if jm.get("karakas"):
        bits.append(f'<h3 class="s" id="jaimini">{T("जैमिनी कारक, कारकांश और आरूढ़ लग्न", "Jaimini Chara Karakas, Karakamsha &amp; Arudha Lagna")}</h3>')
        ak_txt = _pl(lg, jm["ak"]) if jm.get("ak") else "—"
        kk_txt = _sg(lg, jm["karakamsha"]) if jm.get("karakamsha") is not None else "—"
        al_txt = _sg(lg, jm["arudha_lagna"]) if jm.get("arudha_lagna") is not None else "—"
        bits.append(f'<p>{P(f"आत्मकारक: <b>{ak_txt}</b> · कारकांश (D9): <b>{kk_txt}</b> · आरूढ़ लग्न (AL): <b>{al_txt}</b>।", f"Atmakaraka (soul/core drive): <b>{ak_txt}</b> · Karakamsha (AK in D9): <b>{kk_txt}</b> · Arudha Lagna (public image): <b>{al_txt}</b>.")}</p>')
        _KAR = {"AK": ("आत्मकारक (AK)", "Atmakaraka (AK)"), "AmK": ("अमात्यकारक (AmK)", "Amatyakaraka (AmK)"), "BK": ("भ्रातृकारक (BK)", "Bhratrikaraka (BK)"),
                "MK": ("मातृकारक (MK)", "Matrikaraka (MK)"), "PK": ("पुत्रकारक (PK)", "Putrakaraka (PK)"), "GK": ("ज्ञातिकारक (GK)", "Gnatikaraka (GK)"), "DK": ("दारकारक (DK)", "Darakaraka (DK)")}
        jrows = [[T(*_KAR.get(k_name, (k_name, k_name))), _pl(lg, pln), f"{deg:.2f}°"] for k_name, pln, deg in jm["karakas"]]
        bits.append(html_table([T("कारक", "Karaka"), T("ग्रह", "Planet"), T("अंश", "Degree")], jrows))

    # Jaimini Chara Dasha (Sign-by-Sign Sequence)
    cd_rows = tech.get("chara_dasha") or []
    if cd_rows:
        bits.append(f'<h3 class="s" id="charadasha">{T("जैमिनी चर दशा — राशि क्रम", "Jaimini Chara Dasha — Sign-by-Sign Sequence")}</h3>')
        bits.append(f'<p>{P("के.एन. राव पद्धति के अनुसार राशि-आधारित चर दशा; प्रत्येक अवधि में उस राशि का भाव और उसमें बैठे ग्रह मुख्य विषय दिखाते हैं।", "Sign-based Jaimini Chara Dasha (K.N. Rao method); each window highlights the house from Lagna and any natal planets sitting in that sign.")}</p>')
        crows = []
        for r in cd_rows[:12]:
            tag = f" <b>({T('वर्तमान', 'Current')})</b>" if r.get("active") else ""
            occ = ", ".join(_pl(lg, x) for x in r.get("planets") or []) or "—"
            crows.append([
                _sg(lg, r["sign"]) + tag,
                T(f"भाव {r['house']}", f"House {r['house']}"),
                occ,
                _d(lg, r["start"]) + " – " + _d(lg, r["end"]),
            ])
        bits.append(html_table([T("राशि", "Sign"), T("भाव", "House"), T("राशि में ग्रह", "Planets in Sign"), T("अवधि", "Dates")], crows))

    # Nakshatra Pada & Tara Bala Monthly Rhythm
    tr = tech.get("tara") or {}
    if tr:
        bits.append(f'<h3 class="s" id="tarabala">{T("नक्षत्र पाद और तारा बल (मासिक लय)", "Nakshatra Pada &amp; Tara Bala Monthly Rhythm")}</h3>')
        _pd = tr.get("pada", 1)
        bits.append(f'<p>{P(f"जन्म नक्षत्र पाद: <b>पाद {_pd}</b>। हर महीने चंद्रमा जब संपत् (2), क्षेम (4), साधक (6), मित्र (8) और परम मित्र (9) तारा में होता है, तो दैनिक कार्य सहज रहते हैं; विपत् (3), प्रत्यक् (5) और नैधन (7) दिनों में शांत गति रखें।", f"Birth Star Pada: <b>Pada {_pd}</b>. Each month, Moon transits through Sampat, Kshema, Sadhaka, Mitra, and Parama Mitra Taras tend to feel smoother; keep a calmer pace on Vipat, Pratyak, and Naidhana days.")}</p>')

    # KP Star-Lord & Sub-Lord Table
    kps = tech.get("kp_subs") or []
    if kps:
        bits.append(f'<h3 class="s" id="kpsub">{T("केपी नक्षत्र-स्वामी और उप-स्वामी (Sub-Lord)", "KP Star-Lord &amp; Sub-Lord Table")}</h3>')
        def _kb(r):
            return T(f"भाव {r['cusp']} (कस्प)", f"Cusp {r['cusp']}") if r.get("cusp") else _pl(lg, r["body"])
        def _kl(r):
            v = r.get("lon")
            return f"{_sg(lg, int(v // 30))} {int(v % 30)}°{int(v * 60 % 60):02d}′" if v is not None else ""
        krows = [[_kb(r), _kl(r), _pl(lg, r["star"]), _pl(lg, r["sub"]), _pl(lg, r["sub2"])] for r in kps]
        bits.append(html_table([T("लग्न/ग्रह", "Body"), T("स्थिति (केपी)", "Position (KP)"), T("नक्षत्र स्वामी", "Star Lord"), T("उप-स्वामी", "Sub Lord"), T("उप-उप स्वामी", "Sub-Sub")], krows))
        bits.append(f'<p class="fn">{T("केपी तालिका कृष्णमूर्ति अयनांश एवं प्लेसिडस भाव-संधियों से बनी है; बाकी रिपोर्ट लाहिरी अयनांश पर है।", "The KP table uses the Krishnamurti ayanamsa and Placidus cusps, as KP requires; the rest of the report uses Lahiri.")}</p>')

    # Full 16 Divisional Charts (Shodashvarga D1..D60)
    sv = tech.get("shodashvarga") or []
    if sv:
        bits.append(f'<h3 class="s" id="shodash">{T("षोडशवर्ग तालिका (D1 से D60)", "Shodashvarga Table (All 16 Divisional Charts)")}</h3>')
        hdr = [T("वर्ग", "Varga"), T("लग्न", "Asc")] + [_pl(lg, x)[:3] for x in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu")]
        srows = [[r["varga"], _sg(lg, r["Asc"])[:3]] + [_sg(lg, r[x])[:3] for x in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu")] for r in sv]
        bits.append(html_table(hdr, srows))
        vr = tech.get("varga_read") or ""
        if vr:
            bits.append(f'<h3 class="s" id="vargaread">{T("हर वर्ग चार्ट क्या कहता है", "What each divisional chart says")}</h3>' + vr)

    # Current-year Varshaphal
    bits.append(f'<h3 class="s" id="varsha">{T("इस वर्ष का वर्षफल", "This year’s Varshaphal")}</h3>')
    if ythis:
        vp = ythis.get("vp") or {}
        yl = ythis.get("ylord")
        muntha = vp.get("muntha")
        bits.append(
            f'<p>{P("मुन्था (वर्ष-लग्न से चलती हुई राशि) और वर्षेश्वर (पंचवर्गीय बल से चुने पाँच अधिकारियों में से) नीचे हैं। मुद्रा दशा सौर वर्ष की संक्षिप्त विंशोत्तरी है।", "Muntha (the sign that walks year by year from the birth lagna) and Varsheshwara (the year-lord chosen among the five officers, using Panchavargeeya bala) are below. Mudda dasha is the solar year’s compressed Vimshottari.")}</p>'
        )
        kvs = [
            (T("मुन्था", "Muntha"), _sg(lg, muntha) if muntha is not None else "—"),
            (T("वर्षेश्वर", "Varsheshwara"), _pl(lg, yl) if yl else "—"),
        ]
        bits.append("<div class='kv7'>" + "".join(f"<b>{k}</b><span>{v}</span>" for k, v in kvs) + "</div>")
        mud = ythis.get("mudda") or []
        if mud:
            mrows = []
            for a, b, p in mud:
                mrows.append([_pl(lg, p), _d(lg, a) + " – " + _d(lg, b)])
            bits.append(html_table([T("मुद्रा स्वामी", "Mudda lord"), T("अवधि", "Dates")], mrows))
    else:
        bits.append(f'<p>{P("इस वर्ष का सूर्य-वापसी चार्ट उपलब्ध नहीं हुआ।", "The solar-return chart for this year was not available.")}</p>')

    kaal = tech.get("kaal") or {}
    if kaal.get("type") in ("kaal_sarp", "kaal_amrit"):
        bits.append(
            f'<p class="note">{P("कुछ कुंडलियों में राहु-केतु के बीच सभी ग्रह एक ओर दिखते हैं, जिसे कभी-कभी काल सर्प कहा जाता है। शास्त्रों में यह योग विवादित है; यह पुस्तक इसे शाप या भय का विषय नहीं मानती, और इसके लिए कोई सशुल्क उपाय नहीं बेचती।", "In some charts every planet sits on one side of Rahu and Ketu, a pattern sometimes called Kaal Sarp. Classically this yoga is disputed; this book does not treat it as a curse or a source of fear, and it does not sell a paid remedy for it.")}</p>'
        )

    calc = tech.get("calc") or {}
    _AYA = {"lahiri": ("लाहिरी", "Lahiri"), "raman": ("रमन", "Raman"), "kp": ("केपी", "KP")}
    _NODE = {"mean": ("मध्यम", "mean"), "true": ("सत्य", "true")}
    _YR = {"mean365": ("365.25 दिन", "365.25 days"), "360": ("360 दिन", "360 days"),
           "savana360": ("360 दिन", "360 days"), "sidereal": ("सत्य नाक्षत्र वर्ष", "true sidereal year")}
    a_, n_, y_ = calc.get("ayanamsa", "lahiri"), calc.get("node", "mean"), calc.get("year", "sidereal")
    ah, ae = _AYA.get(a_, (a_, a_)); nh, ne = _NODE.get(n_, (n_, n_)); yh, ye = _YR.get(y_, (y_, y_))
    bits.append(
        f'<p class="small">{P(f"गणना विकल्प: अयनांश {ah}, नोड {nh}, वर्ष {yh} (पूर्व-निर्धारित: लाहिरी, मध्यम नोड, सत्य नाक्षत्र वर्ष)। वर्षफल हमेशा सूर्य की सटीक वापसी पर बनता है।", f"Calculation options: ayanamsa {ae}, node {ne}, year {ye} (defaults: Lahiri, mean node, true sidereal year). The annual chart is always cast for the Sun’s exact return.")}</p>'
    )
    return "".join(bits)


def render_match(lg, tech):
    T, P = lg.t, lg.p
    m = (tech or {}).get("match")
    bits = [f'<h3 class="s" id="matching">{T("वैकल्पिक मिलान", "Optional matching")}</h3>']
    if not m:
        bits.append(f'<p>{P("दूसरे व्यक्ति का जन्म-विवरण वैकल्पिक है। यदि आप उसे फ़ॉर्म में जोड़ते हैं, तो अष्टकूट (36 अंक) और मंगल-मेल बिना अतिरिक्त शुल्क के इसी पुस्तक में आ जाता है।", "A second person’s birth details are optional. If you add them on the form, Ashtakoota (36 points) and a Mangal match are included in this book at no extra charge.")}</p>')
        return "".join(bits)
    S = m["score"]
    band = m["band"]
    bits.append(f'<p>{P("यह मिलान प्रवृत्ति का संकेत है, विवाह का आदेश नहीं। अष्टकूट कुल " + str(int(S["total"])) + " अंक (अधिकतम 36)। " + band[1], "This match is a tendency, not a verdict on a marriage. Ashtakoota total " + str(int(S["total"])) + " points (out of 36). " + band[2])}</p>')
    koota = [("varna", "वर्ण", "Varna"), ("vashya", "वश्य", "Vashya"), ("tara", "तारा", "Tara"),
             ("yoni", "योनि", "Yoni"), ("maitri", "मैत्री", "Maitri"), ("gana", "गण", "Gana"),
             ("bhakoot", "भकूट", "Bhakoot"), ("nadi", "नाड़ी", "Nadi")]
    krows = [[lg.t(hi, en), str(S.get(k, ""))] for k, hi, en in koota]
    krows.append([T("योग", "Total"), str(int(S["total"]))])
    bits.append(html_table([T("कूट", "Koota"), T("अंक", "Points")], krows))
    mm = m["mangal_match"]
    if mm == "both":
        bits.append(f'<p>{P("दोनों कुंडलियों में मंगल का ध्यान देने योग्य स्थान है; परंपरा में इसे अक्सर एक-दूसरे का संतुलन माना जाता है, निषेध नहीं।", "Mars draws attention in both charts; tradition often reads this as a balance between the two, not as a ban.")}</p>')
    elif mm == "neither":
        bits.append(f'<p>{P("दोनों कुंडलियों में मंगल का वह स्थान नहीं है जिस पर आमतौर पर अधिक ध्यान दिया जाता है।", "Neither chart has Mars in the houses that usually draw that attention.")}</p>')
    else:
        bits.append(f'<p>{P("एक कुंडली में मंगल का स्थान ध्यान देने योग्य है, दूसरी में नहीं। यह निषेध नहीं; ईमानदार बातचीत और क्रोध को नरम रखना यहाँ भी काम आता है।", "Mars draws attention in one chart and not the other. This is not a ban; honest talk and softening anger still help.")}</p>')
    if m.get("exceptions"):
        bits.append("<ul>" + "".join(f"<li>{P(h, e)}</li>" for h, e in m["exceptions"]) + "</ul>")
    if m.get("same_gender"):
        bits.append(f'<p class="lb-d">{P("दोनों के लिंग एक हैं; अष्टकूट पारंपरिक रूप से स्त्री-पुरुष जोड़े के लिए बना है, इसलिए अंकों को और भी कोमल संकेत की तरह पढ़ें।", "Both people have the same stated gender; Ashtakoota was traditionally framed for a woman–man pair, so read the points as an even softer indication.")}</p>')
    return "".join(bits)


def render_verify(lg, allw, failed, now):
    """Past-years verification: tick what did not match, which then softens the future."""
    T, P = lg.t, lg.p
    from .report_v7 import KIND, PRED_KINDS
    failed = failed or []
    failed_set = {(m.get("kind"), int(m.get("year") or 0)) for m in failed}
    ticks = []
    for kd in PRED_KINDS:
        for w in allw.get(kd, []) if allw else []:
            if not w.get("past"):
                continue
            y = w["start"].year
            ch = " checked" if (kd, y) in failed_set else ""
            label = P(f"{y} के आसपास {KIND[kd]['hi']} — यह मेरे जीवन से नहीं मिला",
                      f"Around {y}, {KIND[kd]['en']} — this did not match my life")
            ticks.append(f'<label><input type="checkbox" class="v7miss" data-kind="{kd}" data-year="{y}" data-month="{w["start"].month}"{ch}> {label}</label>')
    if not ticks:
        body = f'<p>{P("जब पुस्तक किसी बीते समय का अनुमान लगाए, यहाँ चिह्न लगाकर बता सकेंगे कि वह आपके जीवन से नहीं मिला। तब आगे की बात उसी विषय पर कोमल कर दी जाएगी।", "When the book estimates a past period, you will be able to tick here that it did not match your life. Future writing on that subject is then softened.")}</p>'
    else:
        body = (
            f'<p>{P("जो बीते अनुमान आपके जीवन से नहीं मिले, उन्हें चुनें। आगे की बात उसी विषय पर नरम लिखी जाएगी। चिह्न केवल आपकी कुंजी से जुड़े रहते हैं।", "Tick the past estimates that did not match your life. Future writing on that subject is then written more softly. The ticks stay only with your unlock token.")}</p>'
            + "".join(ticks[:20])
            + f'<p><button type="button" class="icsbtn" data-kv3="feedback">{T("चयन सहेजें और पुस्तक फिर बनाएँ", "Save these ticks and rebuild the book")}</button></p>'
        )
    return f'<div class="fb" id="verify">{body}</div>'


def _x(s):
    import html as _h
    return _h.escape(str(s), quote=False)
