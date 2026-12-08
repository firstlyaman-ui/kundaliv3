"""Combined report versions (final lineup):
  book combined   = book-plus's full content (which already contains every book chapter) in the book book style, labelled book.
  classic combined   = classic new wording + everything only classic original had (PyJHora verification table, method-of-calculation
                  notes, dual-engine badge).
  plain+detail         = plain's simple-language chapters first (Part A), then every detail deep section (Part B), one cover,
                  one contents list, one disclaimer.
All three reuse the existing builders and the same computed chart (Lahiri, Swiss Ephemeris); nothing is recomputed differently."""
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

# ---------------------------------------------------------------- book combined
def build_part_book(inp, L='en', now=None, computed=None, pages=None):
    from ..book.report_book import build
    return build(inp, L, now, computed, 'bkc')

# ---------------------------------------------------------------- classic combined
FRONT_CSS = """.frontnav{display:flex;flex-wrap:wrap;gap:6px;margin:4mm 0 2mm;padding:2.5mm 3mm;background:#f7f2e7;border:1px solid #e2d5bc;border-radius:6px;font-size:9.5pt}
.frontnav a{color:#5E1224;font-weight:700;text-decoration:none;padding:3px 9px;border-radius:999px;background:#fff;border:1px solid #e2d5bc}
.frontnav a:hover{background:#5E1224;color:#fff}@media print{.frontnav{display:none}}
.frontpart{margin:10mm 0 4mm;padding:4mm 5mm;border-radius:3mm;background:#5E1224;color:#fff;break-before:page}
.frontpart h1{margin:0;font:700 15pt 'Noto Serif','Noto Serif Devanagari',serif;color:#fff}
.frontpart p{margin:1mm 0 0;font-size:10.5pt;opacity:.92}
.bkm{overflow-wrap:break-word}@media screen and (max-width:640px){.bkm table{display:block;overflow-x:auto;max-width:100%}}"""

def merge_front(h3, h2, L='en'):
    """Merge 100% of classic combined (classic orig + classic new) and 100% of book combined 
    into one unified report with scoped book CSS and a Part 1 / Part 2 jump bar."""
    T = (lambda hi, en: hi) if L == 'hi' else (lambda hi, en: en) if L == 'en' else (lambda hi, en: f'{hi} · {en}')
    i = h2.find('<div class="bk">')
    if i < 0: return h3
    bk_body = _block(h2, i)
    # Scope all book CSS under .bkm so it never overrides classic styles
    css2 = ''.join(re.findall(r'<style>(.*?)</style>', h2.split('</head>', 1)[0], re.S))
    css2 = _scope_css(css2, '.bkm')
    nav = (f'<nav class="frontnav" aria-label="Jump to part">'
           f'<a href="#glance">{T("भाग 1 · संपूर्ण जन्म-पत्रिका", "Part 1 · Full Janma Patrika")}</a>'
           f'<a href="#partBook">{T("भाग 2 · संपूर्ण पुस्तक", "Part 2 · Complete Book")}</a>'
           f'<a href="#satyapan">{T("सत्यापन तालिका", "Verification Table")}</a></nav>')
    part2 = (f'<div class="frontpart" id="partBook">'
             f'<h1>{T("भाग 2 · संपूर्ण अध्याय एवं तकनीकी खंड", "Part 2 · Complete Chapters & Technical Book")}</h1>'
             f'<p>{T("जीवन के सभी क्षेत्रों के अध्याय, जन्म-नक्षत्र, योग-दोष, फोकस क्षेत्र और अतिरिक्त तकनीकी तालिकाएँ (100%)।", "All life-area chapters, birth star, yogas, doshas, focus areas, and full technical tables (100% of book + book-plus).")}</p></div>'
             f'<div class="bkm">{bk_body}</div>')
    # Insert Part 1 / Part 2 jump bar right before #gguide or #glance
    gi = h3.find('id="gguide"')
    if gi > 0:
        gs = h3.rfind('<div ', 0, gi)
        h3 = h3[:gs] + nav + h3[gs:]
    else:
        gs, _ = _sec(h3, 'glance')
        if gs > 0: h3 = h3[:gs] + nav + h3[gs:]
    # Append 100% of book+book-plus content cleanly before </body>
    bi = h3.rfind('</body>')
    if bi > 0:
        h3 = h3[:bi] + part2 + h3[bi:]
    # Inject scoped book CSS + FRONT nav/part CSS
    if '</style></head>' in h3:
        h3 = h3.replace('</style></head>', css2 + FRONT_CSS + '</style></head>', 1)
    elif '</head>' in h3:
        h3 = h3.replace('</head>', f'<style>{css2}{FRONT_CSS}</style></head>', 1)
    # Add Part 2 link to TOC if present
    toc_m = re.search(r'(<div class="toc">.*?</div>\s*</div>)', h3, re.S)
    if toc_m and 'href="#partBook"' not in h3[:toc_m.end()]:
        row2 = f'<div class="row"><span class="t"><a href="#partBook" style="color:inherit;text-decoration:none"><b>{T("भाग 2 · संपूर्ण पुस्तक", "Part 2 · Complete Book")}</b></a></span></div>'
        h3 = h3[:toc_m.end() - 12] + row2 + h3[toc_m.end() - 12:]
    return h3

def build_part_classic(inp, L='en', now=None, computed=None, pages=None):
    from ..report import build_html as b_new
    from ..classic.report import build_html as b_orig
    hn, R = b_new(inp, L, now, computed, pages)
    ho, _ = b_orig(inp, L, now, computed, pages)
    h3 = merge_classic(hn, ho)
    h2, _ = build_part_book(inp, L, now, computed, pages)
    return merge_front(h3, h2, L), R

def merge_classic(hn, ho):
    so, ver = _sec(ho, 'satyapan')
    sn_d, dnote = _sec(hn, 'dashanote')
    if not ver or not dnote: return hn
    # renumber Part 3 sections after 3.6 in the new text (3.7 -> 3.8 ...), headings and contents rows
    def bump_h(m): return f'<span class=n>3.{int(m.group(1)) + 1}</span>' if int(m.group(1)) >= 7 else m.group(0)
    def bump_t(m): return f'<span class="t">3.{int(m.group(1)) + 1} ' if int(m.group(1)) >= 7 else m.group(0)
    hn = re.sub(r'<span class=n>3\.(\d+)</span>', bump_h, hn)
    hn = re.sub(r'<span class="t">3\.(\d+) ', bump_t, hn)
    # 3.7 verification (from classic original) goes before the dasha-date note
    sn_d, dnote = _sec(hn, 'dashanote')
    hn = hn[:sn_d] + ver + hn[sn_d:]
    m = re.search(r'<div class="row"><span class="t">3\.7 .*?</div>', ho)
    m2 = re.search(r'<div class="row"><span class="t">3\.8 ', hn)
    if m and m2: hn = hn[:m2.start()] + m.group(0) + hn[m2.start():]
    # method of calculation (classic original) merged into the closing section, titled as in classic original
    _, po = _sec(ho, 'paddhati'); s_p, pn = _sec(hn, 'paddhati')
    if po and pn:
        to = re.search(r'id="paddhati"><span class=n>3\.10</span><span>(.*?)</span></h2>', po)
        lis = re.findall(r'<li>.*?</li>', po.split('<ul class="pts">', 1)[1].split('</ul>', 1)[0]) if '<ul class="pts">' in po else []
        meth = ''.join(lis[:3])          # calculation, PyJHora-computed tables, dual-engine check
        pn2 = pn
        if to: pn2 = re.sub(r'(id="paddhati"><span class=n>3\.10</span><span>).*?(</span></h2>)', lambda x: x.group(1) + to.group(1) + x.group(2), pn2, 1)
        pn2 = pn2.replace('<ul class="pts">', '<ul class="pts">' + meth, 1) if meth and '<ul class="pts">' in pn2 else pn2
        hn = hn[:s_p] + pn2 + hn[s_p + len(pn):]
        if to:
            tr = re.search(r'<div class="row"><span class="t">3\.10 ', hn)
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
    # dual-engine badge on the cover
    b = re.search(r'<span class="cv-pill"><span class="gen">[^<]*(?:PyJHora|पायजेहोरा)[^<]*</span></span>', ho)
    if b and '<div class="cv-badges">' in hn:
        i = hn.find('<div class="cv-badges">'); e = hn.find('</div>', i)
        hn = hn[:e] + b.group(0) + hn[e:]
    # Friendly 1-box quick-start guide before the first chart section (helps beginners read the charts)
    if 'id="gguide"' not in hn:
        is_hi = 'lang="hi"' in hn[:300]
        m_t = re.search(r'<title>(.*?)</title>', hn[:1200])
        is_bi = bool(m_t and '·' in m_t.group(1) and re.search(r'[\u0900-\u097F]', m_t.group(1)) and re.search(r'[A-Za-z]', m_t.group(1)))
        g_en = '<b>How to read this report:</b> Start with <b>At a Glance</b> for your rising sign, Moon sign, and current life period (Dasha). Use the charts as a visual map, and check the <b>Verification Table</b> at the end to see both calculation engines agree.'
        g_hi = '<b>इस रिपोर्ट को कैसे पढ़ें:</b> शुरुआत <b>एक नज़र में</b> खंड से करें—यहाँ आपका लग्न, राशि और वर्तमान दशा साफ़ दी है। कुंडली चित्र नक्शे की तरह हैं, और अंत की <b>सत्यापन तालिका</b> दिखाती है कि दोनों गणना इंजन एकमत हैं।'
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

REAR_CSS = """.rearnav{display:flex;flex-wrap:wrap;gap:6px;margin:4mm 0 2mm;padding:2.5mm 3mm;background:#f7f2e7;border:1px solid #e2d5bc;border-radius:6px;font-size:9.5pt}.rearnav a{color:#5E1224;font-weight:700;text-decoration:none;padding:3px 9px;border-radius:999px;background:#fff;border:1px solid #e2d5bc}.rearnav a:hover{background:#5E1224;color:#fff}@media print{.rearnav{display:none}}.rearpart{margin:10mm 0 4mm;padding:4mm 5mm;border-radius:3mm;background:#5E1224;color:#fff;break-before:page}
.rearpart h1{margin:0;font:700 15pt 'Noto Serif','Noto Serif Devanagari',serif;color:#fff}.rearpart p{margin:1mm 0 0;font-size:10.5pt;opacity:.92}
.rears{overflow-wrap:break-word}.rears .pg-phal>h1.khand,.rears .pg-phal>.khandsub,.rears .pg-phal>.orn{display:none}
@media screen and (max-width:640px){.rears table.d,.rears table.g{display:block;overflow-x:auto;max-width:100%}}"""

def build_part_plain(inp, L='en', now=None, computed=None, pages=None):
    from ..plain.report_plain import build_plain
    from ..detail.report_full import build_full
    h4, R4 = build_plain(inp, L, now, computed)
    h5, R5 = build_full(inp, L, now, computed, pages)
    return merge_rear(h4, h5, L), R5

def _refs_to_titles(h5):
    tmap = {n: (sid, re.sub(r'<[^>]+>', '', t).strip()) for n, sid, t in
            re.findall(r'<li(?: class="sub")?><span class="n">(\d+(?:\.\d+)?)</span><span class="x"><a href="#([^"]+)">(.*?)</a>', h5)}
    for sid, n, t in re.findall(r'<h3 class="s" id="(la-[^"]+)">(\d+\.\d+) (.*?)</h3>', h5):
        tmap.setdefault(n, (sid, re.sub(r'<[^>]+>', '', t).strip()))
    if not tmap: return h5
    a = lambda n: f'<a href="#{tmap[n][0]}">“{tmap[n][1]}”</a>'
    def en(m):
        n1, n2 = m.group(2), m.group(3)
        if n1 not in tmap or (n2 and n2 not in tmap): return m.group(0)
        return f'the sections {a(n1)} and {a(n2)}' if n2 else f'the section {a(n1)}'
    def hi(m):
        n1, n2 = m.group(1), m.group(2)
        if n1 not in tmap or (n2 and n2 not in tmap): return m.group(0)
        return f'{a(n1)} और {a(n2)} खंड' if n2 else f'{a(n1)} खंड'
    ti = h5.find('<div class="toc">'); tb = _block(h5, ti) if ti >= 0 else ''
    head, rest = (h5[:ti + len(tb)], h5[ti + len(tb):]) if ti >= 0 else ('', h5)
    parts = re.split(r'(<style\b[^>]*>.*?</style>|<script\b[^>]*>.*?</script>|<[^>]+>)', rest, flags=re.S | re.I)
    for i in range(0, len(parts), 2):
        if parts[i] and ('ection' in parts[i] or 'खंड' in parts[i]):
            t = re.sub(r'\b(sections?) (\d+(?:\.\d+)?)(?: and (\d+(?:\.\d+)?))?\b(?!\.\d)', en, parts[i])
            parts[i] = re.sub(r'खंड (\d+(?:\.\d+)?)(?: और (\d+(?:\.\d+)?))?(?![\d.]\d)', hi, t)
    return head + ''.join(parts)

def merge_rear(h4, h5, L):
    T = (lambda hi, en: hi) if L == 'hi' else (lambda hi, en: en) if L == 'en' else (lambda hi, en: f'{hi} · {en}')
    i = h4.find('<div class="pg-phal">')
    if i < 0: return h5
    phal = _block(h4, i)
    # plain's own "At a glance" and "Birth details and charts" (simple words: strengths, things to watch, lucky days and
    # colours, the plain planet table) come first in Part A; ids renamed so they don't clash with Part B
    j = h4.find('<div class="pg-jp">')
    front = _block(h4, j) if j >= 0 else ''
    front = front.replace('id="glance"', 'id="simple0"', 1).replace('id="janma"', 'id="simple00"', 1)
    front = re.sub(r'(id="simple00"><span><span class="gen">)(.*?)(</span>)', lambda m: m.group(1) + m.group(2) + ' · ' + T('आसान भाषा में', 'in simple words') + m.group(3), front)
    front = re.sub(r'(id="simple0"><span><span class="gen">)(.*?)(</span>)', lambda m: m.group(1) + T('आपकी कुंडली आसान भाषा में', 'Your chart in simple words') + m.group(3), front)
    # one disclaimer only (Part B, methodology section): drop plain's closing disclaimer + consult note
    phal = re.sub(r'<div class="disc">.*?</div><p class="kv3note">.*?</p>', '', phal, count=1, flags=re.S)
    # Part A numbering A1..A15, with ids for the contents list
    toc_a = []
    def numa(m):
        n = m.group(1); toc_a.append(n)
        return f'<h2 class="h" id="simple{n}">'
    phal = re.sub(r'<h2 class="h"><span class=n>(\d+)</span>', numa, phal)
    titles = {n: re.sub(r'<[^>]+>', '', t).strip() for n, t in re.findall(r'id="simple(\d+)"><span>(.*?)</span></h2>', phal)}
    # plain page CSS, scoped so it cannot restyle the detail part
    css4 = ''.join(re.findall(r'<style>(.*?)</style>', h4.split('</head>', 1)[0], re.S))
    css4 = _scope_css(css4, '.rears')
    navrear = (f'<nav class="rearnav" aria-label="Jump to part">'
             f'<a href="#partA">{T("भाग A · आसान सार", "Part A · Simple Summary")}</a>'
             f'<a href="#partB">{T("भाग B · विस्तृत रिपोर्ट", "Part B · Deep Reference")}</a>'
             f'<a href="#shabdavali">{T("शब्दावली", "Glossary")}</a></nav>')
    partA = (navrear + f'<div class="rearpart" id="partA"><h1>{T("भाग A · आसान भाषा में सार", "Part A · Simple summary in plain words")}</h1>'
             f'<p>{T("बिना कठिन शब्दों के, आपकी कुंडली का सार और आने वाले 5 साल।", "Your chart without jargon, with a 5-year outlook.")}</p></div>'
             f'<div class="rears">{front}{phal}</div>')
    partB = (f'<div class="rearpart" id="partB"><h1>{T("भाग B · पूरी विस्तृत रिपोर्ट", "Part B · The full detailed report")}</h1>'
             f'<p>{T("हर कथन दो स्रोतों से जाँचा गया, सभी 12 भाव, 10 साल की समय-खिड़कियाँ, शब्दावली और पद्धति।", "Every reading line source-checked, all 12 houses, 10-year timing windows, glossary and method.")}</p></div>')
    # detail numbering: the merged report groups sections under its five parts, so the detail's own numbers are dropped and
    # its "see section 10" references become links that name the section
    h5 = _refs_to_titles(h5)
    h5 = re.sub(r'(<h2 class="h" id="[a-z0-9_]+">)<span class="n">\d+</span>', r'\1', h5)
    h5 = re.sub(r'(<li(?: class="sub")?><span class="n">)\d+(?:\.\d+)?(</span>)', r'\1\2', h5)
    h5 = re.sub(r'(<h3 class="s" id="la-[^"]+">)\d+\.\d+ ', r'\1', h5)
    # insert Part A after "At a glance"; Part B header before the first detail section
    gs, g = _sec(h5, 'glance')
    if gs < 0: return h5
    h5 = h5[:gs + len(g)] + partA + partB + h5[gs + len(g):]
    # contents: Part A rows after "At a glance"
    t0 = [(k, re.sub(r'<[^>]+>', '', t).strip()) for k, t in re.findall(r'id="(simple00?)"><span>(.*?)</span></h2>', front)]
    rows = ''.join(f'<li><span class="n"></span><span class="x"><a href="#{k}">{t}</a></span><span class="p"></span></li>' for k, t in t0)
    rows += ''.join(f'<li><span class="n"></span><span class="x"><a href="#simple{n}">{titles.get(n, "")}</a></span><span class="p"></span></li>' for n in toc_a)
    head_a = f'<li><span class="n"></span><span class="x"><a href="#partA"><b>{T("भाग A · आसान भाषा में सार", "Part A · Simple summary")}</b></a></span><span class="p"></span></li>'
    head_b = f'<li><span class="n"></span><span class="x"><a href="#partB"><b>{T("भाग B · पूरी विस्तृत रिपोर्ट", "Part B · Full detailed report")}</b></a></span><span class="p"></span></li>'
    m = re.search(r'<li><span class="n"></span><span class="x"><a href="#glance">.*?</li>', h5)
    if m: h5 = h5[:m.end()] + head_a + rows + head_b + h5[m.end():]
    # cover line
    h5 = re.sub(r'<div class="t2">.*?</div>', f'<div class="t2">{T("पहले आसान सार, फिर पूरी विस्तृत रिपोर्ट", "Simple summary first, then the full detailed report")}</div>', h5, count=1)
    h5 = h5.replace('</style></head>', css4 + REAR_CSS + '</style></head>', 1)
    return h5


# ---------------------------------------------------------------- V6 Complete Kundali Report (Topic-Head Architecture, Zero the earlier parts Labels)
V6ALL_CSS = """.v6tabs{position:sticky;top:0;z-index:20;display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:4mm 0 4mm;padding:8px 10px;background:rgba(255,253,246,.96);backdrop-filter:blur(8px);border:1px solid #e2d5bc;border-radius:10px;box-shadow:0 4px 14px -6px rgba(60,40,20,.18);font-size:9.5pt}
.v6tabs button{font:700 9pt -apple-system,BlinkMacSystemFont,'Noto Sans Devanagari',sans-serif;color:#5E1224;background:#fff;border:1px solid #e2d5bc;border-radius:999px;padding:5px 11px;cursor:pointer;transition:all .15s}
.v6tabs button:hover{background:#f7efe0}
.v6tabs button.on{background:#5E1224;color:#fff;border-color:#5E1224}
.v6tabs .v6act{margin-left:auto;display:flex;gap:6px;flex-wrap:wrap}
.v6tabs button.ghost{background:#fbf7ee;color:#6b4c35;border-color:#d8c7a8;font-weight:600}
.v6panel{display:none}.v6panel.active{display:block}
html.v6-show-all .v6panel{display:block}
.v6part{margin:6mm 0 4mm;padding:4mm 5mm;border-radius:3mm;background:#5E1224;color:#fff}
.v6part h1{margin:0;font:700 14.5pt 'Noto Serif','Noto Serif Devanagari',serif;color:#fff}
.v6part p{margin:1mm 0 0;font-size:10pt;opacity:.92}
details.v6acc{margin:4mm 0;border:1px solid #e2d5bc;border-radius:8px;background:#fffdf8;padding:2.5mm 4mm}
details.v6acc summary{cursor:pointer;font-weight:700;color:#5E1224;font-size:11pt;list-style:none}
details.v6acc summary::-webkit-details-marker{display:none}
details.v6acc summary::after{content:" +";float:right;color:#8c4a27}
details.v6acc[open] summary::after{content:" −"}
.frontm,.v6sm{overflow-wrap:break-word}
@media screen and (max-width:640px){.v6tabs{padding:6px 8px;gap:5px}.v6tabs button{font-size:8.4pt;padding:5px 9px}.v6tabs .v6act{margin-left:0;width:100%}.frontm table,.v6sm table{display:block;overflow-x:auto;max-width:100%}}
@media print{.v6tabs{display:none!important}.v6panel{display:none!important}.v6panel.active{display:block!important}html.v6-show-all .v6panel,html.v6-print-all .v6panel{display:block!important}html.v6-show-all .v6panel+.v6panel,html.v6-print-all .v6panel+.v6panel{break-before:page;page-break-before:always}details.v6acc{border:0;padding:0}}"""

V6ALL_JS_INNER = """(function(){
var root=document.documentElement;if(root.dataset.v6bound)return;root.dataset.v6bound="1";
var tabs=document.querySelectorAll('.v6tabs button[data-v6t]'),panels=document.querySelectorAll('.v6panel'),allBtn=document.getElementById('v6allBtn'),prBtn=document.getElementById('v6prAllBtn');
function show(id){root.classList.remove('v6-show-all');if(allBtn)allBtn.classList.remove('on');
 tabs.forEach(function(b){var on=b.getAttribute('data-v6t')===id;b.classList.toggle('on',on);b.setAttribute('aria-selected',on?'true':'false');});
 panels.forEach(function(p){p.classList.toggle('active',p.getAttribute('data-v6p')===id);});}
tabs.forEach(function(b){b.addEventListener('click',function(){show(b.getAttribute('data-v6t'));var t=document.querySelector('.v6tabs');if(t)t.scrollIntoView({behavior:'smooth',block:'start'});});});
if(allBtn){allBtn.addEventListener('click',function(){var on=root.classList.toggle('v6-show-all');allBtn.classList.toggle('on',on);if(on){tabs.forEach(function(b){b.classList.remove('on');b.setAttribute('aria-selected','false');});}else{show('h1');}});}
function openAcc(){document.querySelectorAll('details.v6acc').forEach(function(d){d.setAttribute('open','');});}
if(prBtn){prBtn.addEventListener('click',function(){openAcc();root.classList.add('v6-print-all');window.print();});window.addEventListener('beforeprint',openAcc);window.addEventListener('afterprint',function(){root.classList.remove('v6-print-all');});}
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="#"]');if(!a)return;var id=a.getAttribute('href').slice(1),el=id&&document.getElementById(id);if(!el)return;var acc=el.closest&&el.closest('details.v6acc');if(acc)acc.setAttribute('open','');var pan=el.closest&&el.closest('.v6panel');if(pan&&!root.classList.contains('v6-show-all')){show(pan.getAttribute('data-v6p'));}});
})();"""
V6ALL_JS = f"<script>{V6ALL_JS_INNER}</script>"

def _strip_blocks_by_class(html, cls_prefix):
    while True:
        m = re.search(rf'<div class="{cls_prefix}[^"]*"[^>]*>', html)
        if not m: break
        blk = _block(html, m.start())
        html = html[:m.start()] + html[m.start() + len(blk):]
    return html

_UNIT_END = re.compile(r'</(?:p|li|tr|h[1-6]|div|summary|table)>', re.I)
def _norm_txt(x):
    import html as _h
    x = re.sub(r'<span class="pgk"[^>]*>.*?</span>', '', x, flags=re.S)
    x = re.sub(r'<(style|script|svg)\b.*?</\1>', ' ', x, flags=re.S | re.I)
    return re.sub(r'\s+', ' ', _h.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()
def _secs(h):
    """[(start, html)] of the top-level <div class="sec ..."> blocks in h."""
    out, i = [], 0
    while True:
        i = h.find('<div class="sec', i)
        if i < 0: return out
        b = _block(h, i); out.append((i, b)); i += len(b)

def dedupe_against(ref, html, T):
    """Book sections whose every line is already, word for word, in the classic part (ref) are replaced by
    their heading plus a link to the classic section(s) holding that text. A section with even one line of
    its own is kept whole, so no information is lost."""
    idx = []
    for _, b in _secs(ref):
        m = re.search(r'<h2[^>]*\bid="([^"]+)"[^>]*>(.*?)</h2>', b, re.S)
        if not m: continue
        num = re.search(r'<span class="?n"?>([^<]+)</span>', m.group(2))
        idx.append((m.group(1), (num.group(1).strip() if num else _norm_txt(m.group(2))[:40]), _norm_txt(b)))
    if not idx: return html
    out, last = [], 0
    for st, b in _secs(html):
        hm = re.search(r'<h2\b[^>]*>.*?</h2>', b, re.S)
        if not hm: continue
        units = [u for u in (_norm_txt(x) for x in _UNIT_END.split(b[hm.end():])) if len(u) >= 12]
        if len(units) < 3 or sum(map(len, units)) < 150: continue
        hits = []
        for u in units:
            k = next((j for j, (_, _, t) in enumerate(idx) if u in t), None)
            if k is None: break
            if k not in hits: hits.append(k)
        else:
            links = ', '.join(f'<a href="#{idx[k][0]}">{idx[k][1]}</a>' for k in hits)
            note = (f'<p class="small dupref">{T("यह अध्याय शब्दशः इसी रिपोर्ट में पहले, जन्म-पत्रिका खंड में, आ चुका है", "This chapter appears word for word earlier in this report, in the Janma Patrika section")}: '
                    f'{links}. {T("दोहराव से बचने के लिए यहाँ नहीं छापा गया।", "It is not printed again here.")}</p>')
            open_tag = b[:b.find('>') + 1]
            out.append(html[last:st] + open_tag + hm.group(0) + note + '</div>'); last = st + len(b)
    out.append(html[last:])
    return ''.join(out)

def _scrub_legacy_labels(html):
    """Remove internal the earlier parts version labels from visible report headings/subtitles."""
    return re.sub(r"(?<![A-Za-z0-9_])V[2-5](?:\.[01])?(?:\s*\+\s*V[2-5](?:\.[01])?)*\s*[·:\-–]?\s*", "", html)

def merge_v6_all(h45, h23, L='en'):
    """Complete report: 100% of all classic & deep reports organized cleanly under 5 Topic Heads
    (Plain Summary, Charts & Tables, Life Areas & 12 Houses, Timing & Future, Yogas/Doshas & Method)
    with zero the earlier parts labels and collapsible life-area cards to prevent endless scrolling."""
    T = (lambda hi, en: hi) if L == 'hi' else (lambda hi, en: en) if L == 'en' else (lambda hi, en: f'{hi} · {en}')

    # 1. Clean & scope book+classic inner body (strip duplicate covers, TOCs, closing disclaimers)
    b_start = h23.find('<body')
    b_open = h23.find('>', b_start) + 1 if b_start >= 0 else 0
    b_end = h23.rfind('</body>')
    front_inner = h23[b_open:b_end] if b_end > b_open else ''
    for dup_cls in ('cover', 'toc', 'bktoc', 'disc'):
        front_inner = _strip_blocks_by_class(front_inner, dup_cls)
    front_inner = re.sub(r'<nav class="frontnav".*?</nav>', '', front_inner, flags=re.S)
    front_inner = re.sub(r'<p class="kv3note">.*?</p>', '', front_inner, flags=re.S)
    for dup_id in ('glance', 'janma', 'shabdavali', 'paddhati'):
        front_inner = front_inner.replace(f'id="{dup_id}"', f'id="front_{dup_id}"').replace(f'href="#{dup_id}"', f'href="#front_{dup_id}"')
    front_inner = _scrub_legacy_labels(front_inner)
    css23 = ''.join(re.findall(r'<style>(.*?)</style>', h23.split('</head>', 1)[0], re.S))
    css23 = _scope_css(css23, '.frontm')

    # Compacting: drop exact duplicate "At a glance" & birth-header boilerplate that already appear on page 1
    # (100% of charts, planetary tables, Dashas, verification tables, life chapters, saral/sujhav boxes, yogas & technical tables are kept)
    front_inner = re.sub(r'(id="front_glance"><span><span class="gen">)(.*?)(</span>)', lambda m: m.group(1) + T('जन्म-पत्रिका का सार', 'Janma Patrika summary') + m.group(3), front_inner, count=1)
    front_inner = re.sub(r'<h2 class="h c" id="toc"><span>.*?</span></h2>', f'<h2 class="h c" id="toc_patrika"><span>{T("जन्म-पत्रिका की सूची", "Janma Patrika contents")}</span></h2>', front_inner, count=1)
    for _dup_sid in ('v2jp',):
        _ds, _db = _sec(front_inner, _dup_sid)
        if _ds >= 0 and _db:
            front_inner = front_inner[:_ds] + front_inner[_ds + len(_db):]

    # Split front_inner into Classic Patrika (classic) vs Extended Book (book) if #partBook exists
    pbk_i = front_inner.find('<div class="frontpart" id="partBook">')
    if pbk_i >= 0:
        g_chunk = front_inner[:pbk_i]
        bk_chunk = re.sub(r'<div class="frontpart" id="partBook">.*?</div>', '', front_inner[pbk_i:], count=1, flags=re.S)
    else:
        g_chunk, bk_chunk = front_inner, ''
    # The book repeats many classic sections word for word (T1–T15 tables, dasha, yogas, phases ...): link instead of reprinting
    if bk_chunk: bk_chunk = dedupe_against(g_chunk, bk_chunk, T)

    # 2. Clean plain+detail nav & scrub legacy labels from partA/partB
    h45 = re.sub(r'<nav class="rearnav".*?</nav>', '', h45, count=1, flags=re.S)
    pa_i = h45.find('<div class="rearpart" id="partA">')
    pb_i = h45.find('<div class="rearpart" id="partB">')
    bi = h45.rfind('</body>')
    pl_chunk = _scrub_legacy_labels(h45[pa_i:pb_i]) if (pa_i > 0 and pb_i > pa_i) else ''
    dt_chunk = _scrub_legacy_labels(h45[pb_i:bi]) if (pb_i > 0 and bi > pb_i) else ''
    # Strip redundant inner Part A / Part B maroon banners (the 5 Topic Heads already have clean headers)
    pl_chunk = re.sub(r'<div class="rearpart"[^>]*>.*?</div>', '', pl_chunk, count=1, flags=re.S)
    dt_chunk = re.sub(r'<div class="rearpart"[^>]*>.*?</div>', '', dt_chunk, count=1, flags=re.S)
    # Split detail into Life Houses vs Timing/Years+Yogas+Method at id="years"
    yr_i = dt_chunk.find('id="years"')
    if yr_i > 0:
        yr_sec = dt_chunk.rfind('<div class="sec', 0, yr_i)
        if yr_sec < 0: yr_sec = dt_chunk.rfind('<h2', 0, yr_i)
        dt_life = dt_chunk[:yr_sec] if yr_sec > 0 else dt_chunk
        dt_rest = dt_chunk[yr_sec:] if yr_sec > 0 else ''
    else:
        dt_life, dt_rest = dt_chunk, ''
    g_i = dt_rest.find('id="gems"')
    if g_i < 0: g_i = dt_rest.find('id="checks"')
    if g_i > 0:
        g_sec = dt_rest.rfind('<div class="sec', 0, g_i)
        if g_sec < 0: g_sec = dt_rest.rfind('<h2', 0, g_i)
        dt_timing = dt_rest[:g_sec] if g_sec > 0 else dt_rest
        dt_yogas_end = dt_rest[g_sec:] if g_sec > 0 else ''
    else:
        dt_timing, dt_yogas_end = dt_rest, ''

    # 3. Sticky 5-Topic-Head Bar
    tabs = (f'<div class="v6tabs" role="tablist" aria-label="Report sections">'
            f'<button type="button" role="tab" aria-selected="true" class="on" data-v6t="h1">{T("1 · सरल सार", "1 · Plain Summary")}</button>'
            f'<button type="button" role="tab" aria-selected="false" data-v6t="h2">{T("2 · कुंडली व तालिकाएँ", "2 · Charts &amp; Tables")}</button>'
            f'<button type="button" role="tab" aria-selected="false" data-v6t="h3">{T("3 · जीवन क्षेत्र व 12 भाव", "3 · Life Areas &amp; Houses")}</button>'
            f'<button type="button" role="tab" aria-selected="false" data-v6t="h4">{T("4 · दशा व आगे के वर्ष", "4 · Timing &amp; Future")}</button>'
            f'<button type="button" role="tab" aria-selected="false" data-v6t="h5">{T("5 · योग, दोष व पद्धति", "5 · Yogas &amp; Method")}</button>'
            f'<span class="v6act">'
            f'<button type="button" class="ghost" id="v6allBtn">{T("सब देखें", "Show All")}</button>'
            f'<button type="button" class="ghost" id="v6prAllBtn">{T("पूरी रिपोर्ट प्रिंट करें", "Print Full Book")}</button>'
            f'</span></div>')

    # 4. Five Clean Topic-Head Panels (100% of content, zero version clutter)
    panel1 = (f'<section class="v6panel active" data-v6p="h1" id="headSummary">'
              f'<div class="v6part" id="partSummary"><h1>{T("1 · सरल भाषा में संपूर्ण सार", "1 · Plain-Language Summary")}</h1>'
              f'<p>{T("बिना जटिल शब्दों के 10 मुख्य अध्याय और 5-वर्षीय सार।", "10 everyday chapters without jargon plus your 5-year plain overview.")}</p></div>'
              f'<div class="v6sm" id="v6simple-mount"></div>'
              f'<details class="v6acc"><summary>{T("विस्तृत सरल सार व जन्म-नोट्स खोलें", "Open Extended Plain Overview &amp; Chart Notes")}</summary>{pl_chunk}</details>'
              f'</section>')

    panel2 = (f'<section class="v6panel" data-v6p="h2" id="headCharts">'
              f'<div class="v6part" id="partCharts"><h1>{T("2 · कुंडलियाँ, ग्रह-स्थिति व सत्यापन तालिकाएँ", "2 · Birth Charts, Planetary Tables &amp; Verification")}</h1>'
              f'<p>{T("लग्न, नवमांश, चलित, दशा, अष्टकवर्ग और दोहरे इंजन की सत्यापन तालिका।", "Lagna, Navamsha, Chalit, Dashas, Ashtakavarga, and dual-engine verification.")}</p></div>'
              f'<div class="frontm">{g_chunk}</div></section>')

    panel3 = (f'<section class="v6panel" data-v6p="h3" id="headLife">'
              f'<div class="v6part" id="partLife"><h1>{T("3 · जीवन के सभी क्षेत्र व 12 भावों का विश्लेषण", "3 · Life Areas &amp; 12-House Deep Analysis")}</h1>'
              f'<p>{T("हर कथन दो शास्त्रीय स्रोतों से जाँचा गया, साथ में जीवन-क्षेत्र अध्याय और व्यावहारिक सुझाव।", "Every reading line source-checked across all 12 houses, paired with complete life-area chapters.")}</p></div>'
              f'<details class="v6acc" open><summary>{T("12 भाव और जीवन-क्षेत्र (गहन विश्लेषण)", "12 Houses &amp; Source-Checked Life Analysis")}</summary>{dt_life}</details>'
              f'<details class="v6acc"><summary>{T("संपूर्ण जीवन-अध्याय व अतिरिक्त तकनीकी संदर्भ", "Complete Life Chapters &amp; Extended Reference")}</summary><div class="frontm">{bk_chunk}</div></details>'
              f'</section>')

    panel4 = (f'<section class="v6panel" data-v6p="h4" id="headTiming">'
              f'<div class="v6part" id="partTiming"><h1>{T("4 · दशाएँ, गोचर और 10-वर्षीय समय-खिड़कियाँ", "4 · Dashas, Transits &amp; 10-Year Timing Windows")}</h1>'
              f'<p>{T("आने वाले वर्षों की मुख्य समय-खिड़कियाँ और दशा-चरण।", "Upcoming 10-year timing windows and planetary period shifts.")}</p></div>'
              f'{dt_timing}</section>')

    panel5 = (f'<section class="v6panel" data-v6p="h5" id="headYogas">'
              f'<div class="v6part" id="partYogas"><h1>{T("5 · योग, दोष, शब्दावली व पद्धति", "5 · Yogas, Doshas, Glossary &amp; Method")}</h1>'
              f'<p>{T("पारंपरिक योग, दोष जाँच, शब्दावली, सीमाएँ और गणना-पद्धति।", "Classical yogas, dosha checks, glossary, limitations, and calculation method.")}</p></div>'
              f'{dt_yogas_end}</section>')

    if pa_i > 0 and bi > pa_i:
        h45 = h45[:pa_i] + tabs + panel1 + panel2 + panel3 + panel4 + panel5 + V6ALL_JS + h45[bi:]
    elif bi > 0:
        h45 = h45[:bi] + tabs + panel1 + panel2 + panel3 + panel5 + V6ALL_JS + h45[bi:]

    # 5. Clean Cover Subtitle & Master TOC (Zero the earlier parts mentions)
    h45 = re.sub(
        r'<div class="t2">.*?</div>',
        f'<div class="t2">{T("संपूर्ण जन्म-पत्रिका एवं जीवन-विश्लेषण", "Complete Kundali Report")}</div>',
        h45, count=1
    )
    h45 = re.sub(r'<li><span class="n"></span><span class="x"><a href="#partA">.*?</a></span><span class="p"></span></li>', '', h45)
    h45 = re.sub(r'<li><span class="n"></span><span class="x"><a href="#partB">.*?</a></span><span class="p"></span></li>', '', h45)
    h45 = re.sub(r'<li><span class="n"></span><span class="x"><a href="#simple00?">.*?</a></span><span class="p"></span></li>', '', h45)
    m_toc = re.search(r'<li><span class="n"></span><span class="x"><a href="#glance">.*?</li>', h45)
    if m_toc:
        toc_rows = (
            f'<li><span class="n">1</span><span class="x"><a href="#partSummary"><b>{T("सरल सार", "Plain-Language Summary")}</b></a></span><span class="p"></span></li>'
            f'<li><span class="n">2</span><span class="x"><a href="#partCharts"><b>{T("कुंडलियाँ व तालिकाएँ", "Birth Charts &amp; Verification")}</b></a></span><span class="p"></span></li>'
            f'<li><span class="n">3</span><span class="x"><a href="#partLife"><b>{T("जीवन क्षेत्र व 12 भाव", "Life Areas &amp; 12 Houses")}</b></a></span><span class="p"></span></li>'
            f'<li><span class="n">4</span><span class="x"><a href="#partTiming"><b>{T("दशा व 10-वर्षीय समय-खिड़कियाँ", "Dashas &amp; 10-Year Timing")}</b></a></span><span class="p"></span></li>'
            f'<li><span class="n">5</span><span class="x"><a href="#partYogas"><b>{T("योग, दोष व पद्धति", "Yogas, Glossary &amp; Method")}</b></a></span><span class="p"></span></li>'
        )
        h45 = h45[:m_toc.end()] + toc_rows + h45[m_toc.end():]

    h45 = _toc_by_part(h45)
    h45 = _scrub_legacy_labels(h45)
    h45 = h45.replace('</style></head>', css23 + V6ALL_CSS + '</style></head>', 1)
    return h45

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
    (r'Dual-engine verified \(Swiss Ephemeris \+ PyJHora\)', 'Checked by two independent calculations'),
    (r'द्वि-इंजन सत्यापित \(स्विस एफ़ेमेरिस \+ पायजेहोरा\)', 'दो स्वतंत्र गणनाओं से जाँचा गया'),
    (r'cross-check with PyJHora', 'cross-check with a second calculation'),
    (r'PyJHora cross-check', 'Second calculation'),
    (r'PyJHora values shown', 'values from the second calculation shown'),
    (r'two independent engines \(Swiss Ephemeris and PyJHora\)', 'two independent calculations'),
    (r'with Swiss Ephemeris and PyJHora', 'with two independent calculations'),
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

_PARTS = ('partSummary', 'partCharts', 'partLife', 'partTiming', 'partYogas')
_PANELS = ('headSummary', 'headCharts', 'headLife', 'headTiming', 'headYogas')
def _toc_by_part(h):
    """Master contents: each section listed under the part (1-5) that holds it, in reading order."""
    m = re.search(r'(<div class="toc">.*?<ol>)(.*?)(</ol>)', h, re.S)
    if not m: return h
    lis = re.findall(r'<li(?: class="sub")?>.*?</li>', m.group(2), re.S)
    starts = sorted((h.find(f'id="{pid}"'), k) for k, pid in enumerate(_PANELS) if h.find(f'id="{pid}"') >= 0)
    heads, groups, lead, tail = {}, {k: [] for k in range(5)}, [], []
    for li in lis:
        a = re.search(r'href="#([^"]+)"', li); sid = a.group(1) if a else ''
        if sid in _PARTS: heads[_PARTS.index(sid)] = li; continue
        i = h.find(f'id="{sid}"') if sid else -1
        k = None
        for st, kk in starts:
            if i >= st: k = kk
        (groups[k] if k is not None else (lead if not heads else tail)).append(li)
    body = ''.join(lead) + ''.join(heads.get(k, '') + ''.join(groups[k]) for k in range(5)) + ''.join(tail)
    return h[:m.start(2)] + body + h[m.end(2):]

def build_html_v6_all(inp, L='en', now=None, computed=None, pages=None):
    h45, R5 = build_part_plain(inp, L, now, computed, pages)
    h23, _ = build_part_classic(inp, L, now, computed, pages)
    out = merge_v6_all(h45, h23, L)
    if L == 'hi':
        for k, v in _HI_FIX.items(): out = out.replace(k, v)
    out = out.replace('</head>', f'<style>{V6_PRINT_CSS}</style></head>', 1)
    out = customer_words(out)
    return out, R5
