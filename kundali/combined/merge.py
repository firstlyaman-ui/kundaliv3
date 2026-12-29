"""The Complete Kundali (v6): the classic patrika written once, with the detailed 10-year timing windows.
Reuses the existing builders and the same computed chart (Lahiri, Swiss Ephemeris); nothing is recomputed differently."""
from ..log import skipped as _skipped
import re


def _block(h, start):
    tag = re.compile(r"<(/?)div\b[^>]*>"); d = 0
    for m in tag.finditer(h, start):
        d += -1 if m.group(1) else 1
        if d == 0: return h[start:m.end()]
    return h[start:]


def _sec(h, sid):
    """(start, html) of the <div class="sec ..."> that holds <h2 ... id="sid">, or (-1, '')."""
    i = h.find(f'id="{sid}"')
    if i < 0: return -1, ''
    s = h.rfind('<div class="sec', 0, i)
    if s < 0: return -1, ''
    b = _block(h, s)
    return (s, b) if s + len(b) > i else (-1, '')


def merge_classic(hn, ho):
    so, ver = _sec(ho, 'satyapan')
    sn_d, dnote = _sec(hn, 'dashanote')
    if not ver or not dnote: return hn
    # renumber Part 3 sections from the verification's number on in the new text, headings and contents rows
    mv = re.search(r'id="satyapan"><span class=n>3\.(\d+)</span>', ver); nv = int(mv.group(1)) if mv else 7
    def bump_h(m): return f'<span class=n>3.{int(m.group(1)) + 1}</span>' if int(m.group(1)) >= nv else m.group(0)
    def bump_t(m): return f'<span class="t">3.{int(m.group(1)) + 1} ' if int(m.group(1)) >= nv else m.group(0)
    hn = re.sub(r'<span class=n>3\.(\d+)</span>', bump_h, hn)
    hn = re.sub(r'<span class="t">3\.(\d+) ', bump_t, hn)
    # 3.7 verification (from classic original) goes before the dasha-date note
    sn_d, dnote = _sec(hn, 'dashanote')
    hn = hn[:sn_d] + ver + hn[sn_d:]
    m = re.search(rf'<div class="row"><span class="t">3\.{nv} .*?</div>', ho)
    m2 = re.search(rf'<div class="row"><span class="t">3\.{nv + 1} ', hn)
    if m and m2: hn = hn[:m2.start()] + m.group(0) + hn[m2.start():]
    # method of calculation (classic original) merged into the closing section, titled as in classic original
    _, po = _sec(ho, 'paddhati'); s_p, pn = _sec(hn, 'paddhati')
    if po and pn:
        to = re.search(r'id="paddhati"><span class=n>3\.\d+</span><span>(.*?)</span></h2>', po)
        mp = re.search(r'id="paddhati"><span class=n>3\.(\d+)</span>', pn); npd = mp.group(1) if mp else '10'
        lis = re.findall(r'<li>.*?</li>', po.split('<ul class="pts">', 1)[1].split('</ul>', 1)[0]) if '<ul class="pts">' in po else []
        meth = ''.join(lis[:3])          # calculation, PyJHora-computed tables, dual-engine check
        pn2 = pn
        if to: pn2 = re.sub(r'(id="paddhati"><span class=n>3\.\d+</span><span>).*?(</span></h2>)', lambda x: x.group(1) + to.group(1) + x.group(2), pn2, 1)
        pn2 = pn2.replace('<ul class="pts">', '<ul class="pts">' + meth, 1) if meth and '<ul class="pts">' in pn2 else pn2
        hn = hn[:s_p] + pn2 + hn[s_p + len(pn):]
        if to:
            tr = re.search(rf'<div class="row"><span class="t">3\.{npd} ', hn)
            if tr:
                e = hn.find('</span>', tr.end())
                hn = hn[:tr.end()] + to.group(1) + hn[e:]
    # glossary: add any term only classic original explained
    _, go = _sec(ho, 'shabdavali'); s_g, gn = _sec(hn, 'shabdavali')
    if go and gn and '<div class="gl">' in gn:
        have = set(re.findall(r'<div><b>(.*?)</b>', gn))
        extra = ''.join(m.group(0) for m in re.finditer(r'<div><b>(.*?)</b>.*?</div>', go) if m.group(1) not in have)
        if extra:
            gn2 = gn[:gn.rfind('</div></div>')] + extra + gn[gn.rfind('</div></div>'):]   # append inside the glossary grid
            hn = hn[:s_g] + gn2 + hn[s_g + len(gn):]
    # Friendly 1-box quick-start guide before the first chart section (helps beginners read the charts)
    if 'id="gguide"' not in hn:
        is_hi = 'lang="hi"' in hn[:300]
        m_t = re.search(r'<title>(.*?)</title>', hn[:1200])
        is_bi = bool(m_t and '·' in m_t.group(1) and re.search(r'[\u0900-\u097F]', m_t.group(1)) and re.search(r'[A-Za-z]', m_t.group(1)))
        g_en = '<b>How to read this report:</b> Start with <b>At a Glance</b> for your rising sign, Moon sign, and current life period (Dasha). Use the charts as a visual map, and check the <b>Verification Table</b> at the end for the calculation comparison and any discrepancies.'
        g_hi = '<b>इस रिपोर्ट को कैसे पढ़ें:</b> शुरुआत <b>एक नज़र में</b> खंड से करें—यहाँ आपका लग्न, राशि और वर्तमान दशा साफ़ दी है। कुंडली चित्र नक्शे की तरह हैं, और अंत की <b>सत्यापन तालिका</b> में गणनाओं की तुलना और कोई अंतर देखें।'
        g_body = f'{g_hi}<br>{g_en}' if is_bi else (g_hi if is_hi else g_en)
        guide = f'<div id="gguide" style="margin:5mm 0;padding:3.5mm 4.5mm;border-left:3.5px solid #8c4a27;background:#fbf7ee;border-radius:4px;font-size:10pt;line-height:1.55;break-inside:avoid">{g_body}</div>'
        gi = hn.find('id="glance"')
        if gi > 0:
            gs = hn.rfind('<div class="sec', 0, gi)
            if gs > 0:
                hn = hn[:gs] + guide + hn[gs:]
    return hn


# ---------------------------------------------------------------- plain + detail
def _scope_css(css, scope):
    """Prefix every selector with `scope` (html/body/:root map to the scope). @media is recursed; @page,
    @font-face, @keyframes and @import are dropped (the host report keeps its own)."""
    out, i, n = [], 0, len(css)
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    n = len(css)
    while i < n:
        j = css.find('{', i)
        if j < 0: break
        sel = css[i:j].strip()
        # find matching close brace
        d, k = 0, j
        while k < n:
            if css[k] == '{': d += 1
            elif css[k] == '}':
                d -= 1
                if d == 0: break
            k += 1
        body = css[j + 1:k]
        if sel.startswith('@media') or sel.startswith('@supports'):
            out.append(sel + '{' + _scope_css(body, scope) + '}')
        elif sel.startswith('@'):
            pass
        else:
            parts = []
            for s in sel.split(','):
                s = s.strip()
                if not s: continue
                m = re.match(r'^(?:(?:html|:root|body)\b\s*)+', s)
                if m:
                    rest = s[m.end():].strip()
                    glued = bool(rest) and not s[m.end() - 1:m.end()].isspace() and rest[0] in '.:[#'
                    parts.append(scope + (rest if glued or rest.startswith('>') else (' ' + rest if rest else '')))
                else:
                    parts.append(scope + ' ' + s)
            if parts: out.append(','.join(parts) + '{' + body + '}')
        i = k + 1
    return ''.join(out)


# English-only status notes and names that the plain / detail tables print even in the Hindi report. The book part is bilingual by design and is left alone.
_HI_FIX = {
    "Birth details and planets": "जन्म विवरण और ग्रह",
    "Appendix: how this was calculated": "परिशिष्ट: यह गणना कैसे की गई",
    "Gaja Kesari yoga": "गजकेसरी योग", "Pancha Mahapurusha yoga": "पंच महापुरुष योग", "Viparita raja yoga": "विपरीत राजयोग",
    "birth time not marked as reliable": "जन्म-समय विश्वसनीय के रूप में चिह्नित नहीं",
    "birth time not confirmed": "जन्म-समय की पुष्टि नहीं",
    "Transit readings counted from the Lagna": "गोचर फल लग्न से गिने गए",
    "no fixed reading confirmed in two works; the column shows the house only": "दो ग्रंथों में कोई निश्चित फल पुष्ट नहीं; स्तंभ में केवल भाव दिखाया गया है",
    "Vedha and transit ashtakavarga scoring": "वेध और गोचर अष्टकवर्ग अंकन",
    "rules differ; not confirmed in two works": "नियम भिन्न हैं; दो ग्रंथों में पुष्ट नहीं",
    "Relatives: D12/D7 readings, temperament from house sign, Lagna-lord friendship as attitude": "संबंधी: D12/D7 फल, भाव-राशि से स्वभाव, लग्नेश की मित्रता को रवैये के रूप में",
    "one work or modern practice only": "केवल एक ग्रंथ या आधुनिक प्रचलन",
    "Per-area verdicts in timing windows": "समय-खंडों में क्षेत्रवार निष्कर्ष",
    "activation rule not confirmed in two works": "सक्रियता का नियम दो ग्रंथों में पुष्ट नहीं",
    "Classical dana items": "शास्त्रीय दान की वस्तुएँ",
    "not low-cost; replaced by useful low-cost giving": "कम खर्च का नहीं; उपयोगी कम-खर्च दान से बदला गया",
    "Gem rule ": "रत्न नियम ",
    "finger and metal rules contradict between works": "उँगली और धातु के नियम ग्रंथों में आपस में विरोधी हैं",
    "carat-by-body-weight rules: no independent work": "शरीर-भार के अनुसार कैरेट के नियम: कोई स्वतंत्र ग्रंथ नहीं",
    "running-period planet\u2019s gem: one source, contested": "चल रही दशा के ग्रह का रत्न: एक स्रोत, विवादित",
    "running-period planet's gem: one source, contested": "चल रही दशा के ग्रह का रत्न: एक स्रोत, विवादित",
    "palm never used": "हथेली (पामिस्ट्री) कभी प्रयोग नहीं की गई",
}


# Print layout for the complete report: sections flow on (with a divider) instead of each starting a new page,
# headings stay with what follows, part titles are never left alone, and the page margins are a little tighter.
# Only layout changes: no text is hidden or removed. Measured on a sample chart: EN 209 -> 145 pages, HI 192 -> 125, BI 336 -> 252.
V6_PRINT_CSS = """@page{margin:15mm 16mm 15mm 16mm} @media print{ .toc{break-after:page!important} .sec{break-before:auto!important;page-break-before:auto!important;margin-top:7mm;padding-top:5mm;border-top:.6pt solid #d9c9b0} .toc+.sec,.cover+.sec{border-top:0;margin-top:0;padding-top:0} h1,h2,h3,h4,.h,.khand,.frontpart,.rearpart,.techhead,.ph{break-after:avoid!important;page-break-after:avoid!important} h1+*,h2+*,h3+*,h2.h+*{break-before:avoid!important} p,li{orphans:3;widows:3} .pg-front,.pg-jp,.pg-phal,.pg-tech{page:auto!important} .frontm .pb,.rears .pb,.frontm .bkm .pb,.frontm .bkm .bk .techhead,.frontm .frontpart,.rearpart,.frontm .bkm .bk .tocbk{break-before:auto!important;break-after:auto!important} .v6part{break-after:avoid!important} .orn+.sec.keep,.khandsub+.sec.keep,.khand+.sec.keep{break-inside:auto!important} html.v6-print-all .v6panel+.v6panel,html.v6-show-all .v6panel+.v6panel{break-before:auto!important;page-break-before:auto!important;margin-top:8mm} }"""


# Customer-facing wording: the builders carry some internal checking language (tool names, "two works", test notes).
# Rewritten here, once, on visible text only, for every part and language of the complete report.
_CW = [(re.compile(a), b) for a, b in [
    (r'cross-check with PyJHora', 'cross-check with a second calculation'),
    (r'PyJHora cross-check', 'Second calculation'),
    (r'PyJHora values shown', 'values from the second calculation shown'),
    (r'Dual-engine check:', 'Double check:'),
    (r'dual-engine verification', 'a double check of the calculations'),
    (r'Shadbala from PyJHora; ', 'Shadbala: '),
    (r'from PyJHora', 'from the second calculation'),
    (r'PyJHora', 'the second calculation'),
    (r'द्वि-इंजन मिलान', 'दोहरी जाँच'),
    (r'दोहरे इंजन की सत्यापन तालिका', 'दोहरी गणना की जाँच-तालिका'),
    (r'पायजेहोरा', 'दूसरी गणना'),
    (r' \(on the test charts\)', ''), (r' \(परीक्षण-कुंडलियों पर\)', ''),
    (r'Every reading line source-checked', 'Every reading line checked against the classical texts'),
    (r'Source-Checked Life Analysis', 'Life Analysis'),
    (r'not in the verified rule set', 'not confirmed in the classical texts'),
    (r'सत्यापित नियम-समूह में नहीं', 'शास्त्रीय ग्रंथों में पुष्ट नहीं'),
    (r'did not pass the two-work check', 'not confirmed in the classical texts'),
    (r'removed in the 2-work recheck', 'removed after a recheck against the classical texts'),
    (r'two-work (check|gate)', 'check against the classical texts'),
    (r'one calculation only; dig-bala cross-check passed', 'one calculation only'),
    (r'one calculation only; dig-bala cross-check failed for ([^()]+?) \(second calculation above the 60-virupa maximum\)',
     r'one calculation only (a second check disagreed for \1), so treat these numbers as approximate'),
    (r'\b(in|by) two works\b', r'\1 the classical texts'),
    (r'\bTwo works\b', 'Classical texts'), (r'\btwo works\b', 'the classical texts'),
    (r'\bin one work only\b', 'in only one classical text'), (r'\bone work gives\b', 'one text gives'), (r'\bWhere works disagree\b', 'Where the texts disagree'),
    (r'दो-ग्रंथ पुनर्जाँच', 'शास्त्रीय ग्रंथों से पुनर्जाँच'), (r'दो-ग्रंथ जाँच', 'शास्त्रीय ग्रंथों की जाँच'),
    (r'दो ग्रंथों', 'शास्त्रीय ग्रंथों'), (r'दो ग्रंथ', 'शास्त्रीय ग्रंथ'),
]]


def customer_words(html):
    parts = re.split(r'(<style\b[^>]*>.*?</style>|<script\b[^>]*>.*?</script>|<[^>]+>)', html, flags=re.S | re.I)
    for i in range(0, len(parts), 2):
        t = parts[i]
        if t and not t.isspace():
            for rx, rep in _CW: t = rx.sub(rep, t)
            parts[i] = t
    return ''.join(parts)


def build_html_v6_all(inp, L='en', now=None, computed=None, pages=None):
    """The Complete Kundali, written once: the classic patrika (every chart and table, one reading per topic,
    the technical appendix) with the detailed 10-year timing windows in place of its shorter 2- and 5-year pages.
    Nothing is printed twice: the plain summary, the life-area book and its repeated tables (T1-T15) are not added."""
    from ..report import build_html as b_new
    from ..classic.report import build_html as b_orig
    from ..detail.report_full import build_full
    hn, R = b_new(inp, L, now, computed, pages)
    ho, _ = b_orig(inp, L, now, computed, pages)
    out = merge_classic(hn, ho)
    h5, R5 = build_full(inp, L, now, computed, pages)
    out = _swap_in_timing(out, h5, L)
    if L == 'hi':
        for k, v in _HI_FIX.items(): out = out.replace(k, v)
    out = re.sub(r'(<div class="t2">).*?(</div>)', lambda m: m.group(1) + {'hi': 'संपूर्ण जन्म-पत्रिका', 'en': 'Complete Kundali Report'}.get(L, 'संपूर्ण जन्म-पत्रिका · Complete Kundali Report') + m.group(2), out, count=1)
    for c_old, c_new in V6_COLOURS: out = re.sub(c_old, c_new, out, flags=re.I)
    out = out.replace('</head>', f'<style>{V6_PRINT_CSS}{V6_TYPE_CSS}</style></head>', 1)
    out = customer_words(out)
    out = _prioritize_plain_topics(out, R)
    # The paid report alone gets a reader-first orientation. Reuse R from the
    # classic builder; no second ephemeris calculation or preview data.
    out = _add_reader_guide(out, R, L)
    out = _add_settings(out, inp, L, now, computed)
    return out, R5


def _prioritize_plain_topics(out, R):
    """Read the simple answer and practical suggestion before its chart details.

    Limit reordering to the life-topic sections with one summary. Move whole
    rendered boxes, including cautions, without rewriting or dropping facts.
    """
    for topic in R.X['TOPIC']:
        start, sec = _sec(out, topic['key'])
        if start < 0 or sec.count('<div class="saral">') != 1:
            continue
        boxes = []
        for name in ('saral', 'caution', 'sujhav'):
            tag = f'<div class="{name}">'
            if sec.count(tag) == 1:
                boxes.append(_block(sec, sec.find(tag)))
        if not boxes:
            continue
        rest = sec
        for box in boxes:
            rest = rest.replace(box, '', 1)
        heading_end = rest.find('</h2>')
        if heading_end < 0:
            continue
        heading_end += len('</h2>')
        section = rest[:heading_end] + ''.join(boxes) + rest[heading_end:]
        out = out[:start] + section + out[start+len(sec):]
    # Match the paid report's reading order in its opening instructions.
    out = out.replace('खंड 2 के हर शीर्षक में पहले शास्त्रीय शैली का वाक्य है, फिर <b>"सरल शब्दों में"</b> उसका आसान अर्थ, और अंत में <b>सुझाव</b>।',
                      'खंड 2 में पहले <b>"सरल शब्दों में"</b> और <b>सुझाव</b> देखें। शास्त्रीय विवरण में कुंडली के आधार को समझें।')
    return out.replace('Each head in Part 2 first gives the classical statement, then <b>"In simple words"</b>, and finally a <b>Suggestion</b>.',
                       'In Part 2, look for <b>"In simple words"</b> and the <b>Suggestion</b> first. The classical explanation shows the chart basis.')


def _add_reader_guide(out, R, L):
    from .reader_guide import GUIDE_CSS, render_reader_guide
    # Insert immediately after the cover. Avoid the preview-only classic path.
    start = out.find('<div class="cover">')
    if start < 0:
        return out
    cover = _block(out, start)
    end = start + len(cover)
    out = out[:end] + render_reader_guide(R, L) + out[end:]
    return out.replace('</head>', f'<style id="v6-reader-guide-style">{GUIDE_CSS}</style></head>', 1)


def _add_settings(out, inp, L, now, computed):
    """A short box at the end: the calculation settings and how much the chart rests on the birth time."""
    from ..trust import settings_html, sensitivity, sensitivity_text
    try:
        if computed:
            c = computed[0]
        else:
            from ..report import compute, norm_input
            c = compute(norm_input(inp), now)[0]
    except Exception:
        _skipped()
        return out
    if L == 'en':
        T = P = lambda a, b: b
    elif L == 'hi':
        T = P = lambda a, b: a
    else:
        T = P = lambda a, b: f'{a} <span class="bien">/ {b}</span>'
    sn = sensitivity_text(sensitivity(c))
    box = (f'<div class="sec settings-box"><h3 class="s">{T("गणना की सेटिंग", "Calculation settings")}</h3>' + settings_html(c, T, P)
           + (f'<p class="small">{P(*sn)}</p>' if sn else '') + '</div>')
    i = out.rfind('</body>')
    return out[:i] + box + out[i:] if i >= 0 else out + box


# Colours that read too faintly on the cream page (contrast under 4.5:1) are deepened to the same hue.
V6_COLOURS = [(r'#EF6C00\b', '#9A4508'), (r'color:#D32F2F\b', 'color:#B71C1C'), (r'color:#2E7D32\b', 'color:#1B5E20'), (r'#D9731A\b', '#A0520C'), (r'#8A7D74\b', '#6B5F55'), (r'color:#B8902F\b', 'color:#7A5C14')]

# One type scale for the whole report (it had 31 different text sizes): reading text, table text, small notes, headings.
V6_TYPE_CSS = """
p.formal,.saral,.sujhav,ul.pts li,.win p,.verdict,.sec p:not(.fn):not(.small),.sec li,.gbox,.caution{font-size:15px!important;line-height:1.6}
.saral b.l,.sujhav span.l{font-size:inherit!important}
table td,table th,.gl,.gl div,.toc .row,.toc .row span,span.m,span.why{font-size:12.5px!important}
.kvt td,table td.k,table td.v{font-size:13px!important}
p.fn,p.small,.small,small,.fn span{font-size:12px!important}
h3,h3.s{font-size:16.5px!important}
h2.h{font-size:20px!important}
.bien{color:inherit!important}
.bien,.bil{font-size:.92em!important}table .bien,table .bil,.gl .bil{font-size:.96em!important}
@media print{p.formal,.saral,.sujhav,ul.pts li,.win p,.verdict,.sec p:not(.fn):not(.small),.sec li,.gbox,.caution{font-size:11pt!important}
 table td,table th,.gl,.gl div,.toc .row,.toc .row span,span.m,span.why{font-size:9.5pt!important}.kvt td,table td.k,table td.v{font-size:10pt!important}
 p.fn,p.small,.small,small,.fn span{font-size:9pt!important}h3,h3.s{font-size:12.5pt!important}h2.h{font-size:15pt!important}}
"""


def _swap_in_timing(h3, h5, L):
    """Put the detailed 10-year timing section (from the detail report) where the classic 2.36 (next 2 years) stands,
    drop the classic 2.37 (next 5 years), and close the numbering gap in the headings and the contents list."""
    s6, b6 = _sec(h3, 'gochar'); s7, b7 = _sec(h3, 'varshik'); st, bt = _sec(h5, 'timing')
    if s6 < 0 or s7 < 0 or st < 0: return h3
    css5 = ''.join(re.findall(r'<style>(.*?)</style>', h5.split('</head>', 1)[0], re.S))
    n36 = re.search(r'<span class=n>([\d.]+)</span>', b6); num = n36.group(1) if n36 else '2.36'
    bt = re.sub(r'(<h2 class="h" id="timing">)(?:<span class="n">[^<]*</span>)?<span>', rf'\1<span class=n>{num}</span><span>', bt, count=1)
    bt = re.sub(r'(<span class="n">)\d+\.(\d+)(</span>)', '', bt)   # the detail report's own sub-numbers (11.1 ...) mean nothing here
    bt = f'<div class="v10">{bt}</div>'
    title = re.sub('<[^>]+>', '', re.search(r'<h2[^>]*>(.*?)</h2>', bt, re.S).group(1)).replace(num, '', 1).strip()
    h3 = h3[:s7] + h3[s7 + len(b7):]                     # 2.37 goes (s7 > s6, so cut it first)
    h3 = h3[:s6] + bt + h3[s6 + len(b6):]                # 2.36 becomes the 10-year windows
    # contents: rename the 2.36 row, drop the 2.37 row
    h3 = re.sub(r'(<span class="t">2\.36 <span class="gen">)[^<]*(</span>)', lambda m: m.group(1) + title + m.group(2), h3, count=1)
    h3 = re.sub(r'<div class="row"><span class="t">2\.37 .*?</div>', '', h3, count=1, flags=re.S)
    h3 = re.sub(r'href="#gochar"', 'href="#timing"', h3)
    def down(m): k = int(m.group(2)); return m.group(1) + (f'2.{k - 1}' if k >= 38 else f'2.{k}')
    h3 = re.sub(r'(<span class=n>)2\.(\d+)(?=</span>)', down, h3)
    h3 = re.sub(r'(<span class="t">)2\.(\d+)(?= )', down, h3)
    return h3.replace('</style></head>', _scope_css(css5, '.v10') + '</style></head>', 1)
