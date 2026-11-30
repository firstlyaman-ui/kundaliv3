"""Combined report versions (final lineup):
  V2 combined   = V2.1's full content (which already contains every V2 chapter) in the V2 book style, labelled V2.
  V3 combined   = V3 new wording + everything only V3 original had (PyJHora verification table, method-of-calculation
                  notes, dual-engine badge).
  V4+V5         = V4's simple-language chapters first (Part A), then every V5 deep section (Part B), one cover,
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
    return s, _block(h, s)

# ---------------------------------------------------------------- V2 combined
def build_html_v2c(inp, L='en', now=None, computed=None, pages=None):
    from ..v2.report_v2 import build
    return build(inp, L, now, computed, 'v2c')

# ---------------------------------------------------------------- V3 combined
V23_CSS = """.v23nav{display:flex;flex-wrap:wrap;gap:6px;margin:4mm 0 2mm;padding:2.5mm 3mm;background:#f7f2e7;border:1px solid #e2d5bc;border-radius:6px;font-size:9.5pt}
.v23nav a{color:#5E1224;font-weight:700;text-decoration:none;padding:3px 9px;border-radius:999px;background:#fff;border:1px solid #e2d5bc}
.v23nav a:hover{background:#5E1224;color:#fff}@media print{.v23nav{display:none}}
.v23part{margin:10mm 0 4mm;padding:4mm 5mm;border-radius:3mm;background:#5E1224;color:#fff;break-before:page}
.v23part h1{margin:0;font:700 15pt 'Noto Serif','Noto Serif Devanagari',serif;color:#fff}
.v23part p{margin:1mm 0 0;font-size:10.5pt;opacity:.92}
.v2m{overflow-wrap:break-word}@media screen and (max-width:640px){.v2m table{display:block;overflow-x:auto;max-width:100%}}"""

def merge_v23(h3, h2, L='en'):
    """Merge 100% of V3 combined (V3 orig + V3 new) and 100% of V2 combined (V2 + V2.1)
    into one unified report with scoped V2 CSS and a Part 1 / Part 2 jump bar."""
    T = (lambda hi, en: hi) if L == 'hi' else (lambda hi, en: en) if L == 'en' else (lambda hi, en: f'{hi} · {en}')
    i = h2.find('<div class="v2">')
    if i < 0: return h3
    v2_body = _block(h2, i)
    # Scope all V2 CSS under .v2m so it never overrides V3 styles
    css2 = ''.join(re.findall(r'<style>(.*?)</style>', h2.split('</head>', 1)[0], re.S))
    css2 = _scope_css(css2, '.v2m')
    nav = (f'<nav class="v23nav" aria-label="Jump to part">'
           f'<a href="#glance">{T("भाग 1 · V3 संपूर्ण जन्म-पत्रिका", "Part 1 · V3 Full Janma Patrika")}</a>'
           f'<a href="#partV2">{T("भाग 2 · V2 + V2.1 संपूर्ण पुस्तक", "Part 2 · V2 + V2.1 Complete Book")}</a>'
           f'<a href="#satyapan">{T("सत्यापन तालिका", "Verification Table")}</a></nav>')
    part2 = (f'<div class="v23part" id="partV2">'
             f'<h1>{T("भाग 2 · V2 + V2.1 संपूर्ण अध्याय एवं तकनीकी खंड", "Part 2 · V2 + V2.1 Complete Chapters & Technical Book")}</h1>'
             f'<p>{T("जीवन के सभी क्षेत्रों के अध्याय, जन्म-नक्षत्र, योग-दोष, फोकस क्षेत्र और अतिरिक्त तकनीकी तालिकाएँ (100% V2 + V2.1)।", "All life-area chapters, birth star, yogas, doshas, focus areas, and full technical tables (100% of V2 + V2.1).")}</p></div>'
             f'<div class="v2m">{v2_body}</div>')
    # Insert Part 1 / Part 2 jump bar right before #v3guide or #glance
    gi = h3.find('id="v3guide"')
    if gi > 0:
        gs = h3.rfind('<div ', 0, gi)
        h3 = h3[:gs] + nav + h3[gs:]
    else:
        gs, _ = _sec(h3, 'glance')
        if gs > 0: h3 = h3[:gs] + nav + h3[gs:]
    # Append 100% of V2+V2.1 content cleanly before </body>
    bi = h3.rfind('</body>')
    if bi > 0:
        h3 = h3[:bi] + part2 + h3[bi:]
    # Inject scoped V2 CSS + V23 nav/part CSS
    if '</style></head>' in h3:
        h3 = h3.replace('</style></head>', css2 + V23_CSS + '</style></head>', 1)
    elif '</head>' in h3:
        h3 = h3.replace('</head>', f'<style>{css2}{V23_CSS}</style></head>', 1)
    # Add Part 2 link to TOC if present
    toc_m = re.search(r'(<div class="toc">.*?</div>\s*</div>)', h3, re.S)
    if toc_m and 'href="#partV2"' not in h3[:toc_m.end()]:
        row2 = f'<div class="row"><span class="t"><a href="#partV2" style="color:inherit;text-decoration:none"><b>{T("भाग 2 · V2 + V2.1 संपूर्ण पुस्तक", "Part 2 · V2 + V2.1 Complete Book")}</b></a></span></div>'
        h3 = h3[:toc_m.end() - 12] + row2 + h3[toc_m.end() - 12:]
    return h3

def build_html_v3c(inp, L='en', now=None, computed=None, pages=None):
    from ..report import build_html as b_new
    from ..v3orig.report import build_html as b_orig
    hn, R = b_new(inp, L, now, computed, pages)
    ho, _ = b_orig(inp, L, now, computed, pages)
    h3 = merge_v3(hn, ho)
    h2, _ = build_html_v2c(inp, L, now, computed, pages)
    return merge_v23(h3, h2, L), R

def merge_v3(hn, ho):
    so, ver = _sec(ho, 'satyapan')
    sn_d, dnote = _sec(hn, 'dashanote')
    if not ver or not dnote: return hn
    # renumber Part 3 sections after 3.6 in the new text (3.7 -> 3.8 ...), headings and contents rows
    def bump_h(m): return f'<span class=n>3.{int(m.group(1)) + 1}</span>' if int(m.group(1)) >= 7 else m.group(0)
    def bump_t(m): return f'<span class="t">3.{int(m.group(1)) + 1} ' if int(m.group(1)) >= 7 else m.group(0)
    hn = re.sub(r'<span class=n>3\.(\d+)</span>', bump_h, hn)
    hn = re.sub(r'<span class="t">3\.(\d+) ', bump_t, hn)
    # 3.7 verification (from V3 original) goes before the dasha-date note
    sn_d, dnote = _sec(hn, 'dashanote')
    hn = hn[:sn_d] + ver + hn[sn_d:]
    m = re.search(r'<div class="row"><span class="t">3\.7 .*?</div>', ho)
    m2 = re.search(r'<div class="row"><span class="t">3\.8 ', hn)
    if m and m2: hn = hn[:m2.start()] + m.group(0) + hn[m2.start():]
    # method of calculation (V3 original) merged into the closing section, titled as in V3 original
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
    # glossary: add any term only V3 original explained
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
    if 'id="v3guide"' not in hn:
        is_hi = 'lang="hi"' in hn[:300]
        m_t = re.search(r'<title>(.*?)</title>', hn[:1200])
        is_bi = bool(m_t and '·' in m_t.group(1) and re.search(r'[\u0900-\u097F]', m_t.group(1)) and re.search(r'[A-Za-z]', m_t.group(1)))
        g_en = '<b>How to read this report:</b> Start with <b>At a Glance</b> for your rising sign, Moon sign, and current life period (Dasha). Use the charts as a visual map, and check the <b>Verification Table</b> at the end to see both calculation engines agree.'
        g_hi = '<b>इस रिपोर्ट को कैसे पढ़ें:</b> शुरुआत <b>एक नज़र में</b> खंड से करें—यहाँ आपका लग्न, राशि और वर्तमान दशा साफ़ दी है। कुंडली चित्र नक्शे की तरह हैं, और अंत की <b>सत्यापन तालिका</b> दिखाती है कि दोनों गणना इंजन एकमत हैं।'
        g_body = f'{g_hi}<br>{g_en}' if is_bi else (g_hi if is_hi else g_en)
        guide = f'<div id="v3guide" style="margin:5mm 0;padding:3.5mm 4.5mm;border-left:3.5px solid #8c4a27;background:#fbf7ee;border-radius:4px;font-size:10pt;line-height:1.55;break-inside:avoid">{g_body}</div>'
        gi = hn.find('id="glance"')
        if gi > 0:
            gs = hn.rfind('<div class="sec', 0, gi)
            if gs > 0:
                hn = hn[:gs] + guide + hn[gs:]
    return hn

# ---------------------------------------------------------------- V4 + V5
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

V45_CSS = """.v45nav{display:flex;flex-wrap:wrap;gap:6px;margin:4mm 0 2mm;padding:2.5mm 3mm;background:#f7f2e7;border:1px solid #e2d5bc;border-radius:6px;font-size:9.5pt}.v45nav a{color:#5E1224;font-weight:700;text-decoration:none;padding:3px 9px;border-radius:999px;background:#fff;border:1px solid #e2d5bc}.v45nav a:hover{background:#5E1224;color:#fff}@media print{.v45nav{display:none}}.v45part{margin:10mm 0 4mm;padding:4mm 5mm;border-radius:3mm;background:#5E1224;color:#fff;break-before:page}
.v45part h1{margin:0;font:700 15pt 'Noto Serif','Noto Serif Devanagari',serif;color:#fff}.v45part p{margin:1mm 0 0;font-size:10.5pt;opacity:.92}
.v45s{overflow-wrap:break-word}.v45s .pg-phal>h1.khand,.v45s .pg-phal>.khandsub,.v45s .pg-phal>.orn{display:none}
@media screen and (max-width:640px){.v45s table.d,.v45s table.g{display:block;overflow-x:auto;max-width:100%}}"""

def build_html_v45(inp, L='en', now=None, computed=None, pages=None):
    from ..v4.report_v4 import build_html_v4
    from ..v5.report_v5full import build_html_v5full
    h4, R4 = build_html_v4(inp, L, now, computed)
    h5, R5 = build_html_v5full(inp, L, now, computed, pages)
    return merge_v45(h4, h5, L), R5

def merge_v45(h4, h5, L):
    T = (lambda hi, en: hi) if L == 'hi' else (lambda hi, en: en) if L == 'en' else (lambda hi, en: f'{hi} · {en}')
    i = h4.find('<div class="pg-phal">')
    if i < 0: return h5
    phal = _block(h4, i)
    # V4's own "At a glance" and "Birth details and charts" (simple words: strengths, things to watch, lucky days and
    # colours, the plain planet table) come first in Part A; ids renamed so they don't clash with Part B
    j = h4.find('<div class="pg-jp">')
    front = _block(h4, j) if j >= 0 else ''
    front = front.replace('id="glance"', 'id="simple0"', 1).replace('id="janma"', 'id="simple00"', 1)
    front = re.sub(r'(id="simple00?"><span><span class="gen">)(.*?)(</span>)', lambda m: m.group(1) + m.group(2) + ' · ' + T('आसान भाषा में', 'in simple words') + m.group(3), front)
    # one disclaimer only (Part B, methodology section): drop V4's closing disclaimer + consult note
    phal = re.sub(r'<div class="disc">.*?</div><p class="kv3note">.*?</p>', '', phal, count=1, flags=re.S)
    # Part A numbering A1..A15, with ids for the contents list
    toc_a = []
    def numa(m):
        n = m.group(1); toc_a.append(n)
        return f'<h2 class="h" id="simple{n}"><span class=n>A{n}</span>'
    phal = re.sub(r'<h2 class="h"><span class=n>(\d+)</span>', numa, phal)
    titles = {n: re.sub(r'<[^>]+>', '', t).strip() for n, t in re.findall(r'id="simple(\d+)"><span class=n>A\d+</span><span>(.*?)</span></h2>', phal)}
    # V4 page CSS, scoped so it cannot restyle the V5 part
    css4 = ''.join(re.findall(r'<style>(.*?)</style>', h4.split('</head>', 1)[0], re.S))
    css4 = _scope_css(css4, '.v45s')
    nav45 = (f'<nav class="v45nav" aria-label="Jump to part">'
             f'<a href="#partA">{T("भाग A · आसान सार", "Part A · Simple Summary")}</a>'
             f'<a href="#partB">{T("भाग B · विस्तृत रिपोर्ट", "Part B · Deep Reference")}</a>'
             f'<a href="#shabdavali">{T("शब्दावली", "Glossary")}</a></nav>')
    partA = (nav45 + f'<div class="v45part" id="partA"><h1>{T("भाग A · आसान भाषा में सार", "Part A · Simple summary in plain words")}</h1>'
             f'<p>{T("बिना कठिन शब्दों के, आपकी कुंडली का सार और आने वाले 5 साल।", "Your chart without jargon, with a 5-year outlook.")}</p></div>'
             f'<div class="v45s">{front}{phal}</div>')
    partB = (f'<div class="v45part" id="partB"><h1>{T("भाग B · पूरी विस्तृत रिपोर्ट", "Part B · The full detailed report")}</h1>'
             f'<p>{T("हर कथन दो स्रोतों से जाँचा गया, सभी 12 भाव, 10 साल की समय-खिड़कियाँ, शब्दावली और पद्धति।", "Every reading line source-checked, all 12 houses, 10-year timing windows, glossary and method.")}</p></div>')
    # V5 numbering B1..B14 (headings + contents list)
    h5 = re.sub(r'(<h2 class="h" id="[a-z0-9_]+"><span class="n">)(\d+)(</span>)', lambda m: m.group(1) + 'B' + m.group(2) + m.group(3), h5)
    h5 = re.sub(r'(<li(?: class="sub")?><span class="n">)(\d+(?:\.\d+)?)(</span>)', lambda m: m.group(1) + 'B' + m.group(2) + m.group(3), h5)
    # insert Part A after "At a glance"; Part B header before the first V5 section
    gs, g = _sec(h5, 'glance')
    if gs < 0: return h5
    h5 = h5[:gs + len(g)] + partA + partB + h5[gs + len(g):]
    # contents: Part A rows after "At a glance"
    t0 = [(k, re.sub(r'<[^>]+>', '', t).strip()) for k, t in re.findall(r'id="(simple00?)"><span>(.*?)</span></h2>', front)]
    rows = ''.join(f'<li><span class="n"></span><span class="x"><a href="#{k}">{t}</a></span><span class="p"></span></li>' for k, t in t0)
    rows += ''.join(f'<li><span class="n">A{n}</span><span class="x"><a href="#simple{n}">{titles.get(n, "")}</a></span><span class="p"></span></li>' for n in toc_a)
    head_a = f'<li><span class="n"></span><span class="x"><a href="#partA"><b>{T("भाग A · आसान भाषा में सार", "Part A · Simple summary")}</b></a></span><span class="p"></span></li>'
    head_b = f'<li><span class="n"></span><span class="x"><a href="#partB"><b>{T("भाग B · पूरी विस्तृत रिपोर्ट", "Part B · Full detailed report")}</b></a></span><span class="p"></span></li>'
    m = re.search(r'<li><span class="n"></span><span class="x"><a href="#glance">.*?</li>', h5)
    if m: h5 = h5[:m.end()] + head_a + rows + head_b + h5[m.end():]
    # cover line
    h5 = re.sub(r'<div class="t2">.*?</div>', f'<div class="t2">{T("V4+V5 · पहले आसान सार, फिर पूरी विस्तृत रिपोर्ट", "V4+V5 · Simple summary first, then the full detailed report")}</div>', h5, count=1)
    h5 = h5.replace('</style></head>', css4 + V45_CSS + '</style></head>', 1)
    return h5


# ---------------------------------------------------------------- V6 Complete Kundali Report (Topic-Head Architecture, Zero V2-V5 Labels)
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
.v23m,.v6sm{overflow-wrap:break-word}
@media screen and (max-width:640px){.v6tabs{padding:6px 8px;gap:5px}.v6tabs button{font-size:8.4pt;padding:5px 9px}.v6tabs .v6act{margin-left:0;width:100%}.v23m table,.v6sm table{display:block;overflow-x:auto;max-width:100%}}
@media print{.v6tabs{display:none!important}.v6panel{display:none!important}.v6panel.active{display:block!important}html.v6-show-all .v6panel,html.v6-print-all .v6panel{display:block!important}html.v6-show-all .v6panel+.v6panel,html.v6-print-all .v6panel+.v6panel{break-before:page;page-break-before:always}details.v6acc{border:0;padding:0}}"""

V6ALL_JS_BODY = """(function(){
var root=document.documentElement,tabs=document.querySelectorAll('.v6tabs button[data-v6t]'),panels=document.querySelectorAll('.v6panel'),allBtn=document.getElementById('v6allBtn'),prBtn=document.getElementById('v6prAllBtn');
function show(id){root.classList.remove('v6-show-all');if(allBtn)allBtn.classList.remove('on');
 tabs.forEach(function(b){var on=b.getAttribute('data-v6t')===id;b.classList.toggle('on',on);b.setAttribute('aria-selected',on?'true':'false');});
 panels.forEach(function(p){p.classList.toggle('active',p.getAttribute('data-v6p')===id);});}
tabs.forEach(function(b){b.addEventListener('click',function(){show(b.getAttribute('data-v6t'));var t=document.querySelector('.v6tabs');if(t)t.scrollIntoView({behavior:'smooth',block:'start'});});});
if(allBtn){allBtn.addEventListener('click',function(){var on=root.classList.toggle('v6-show-all');allBtn.classList.toggle('on',on);if(on){tabs.forEach(function(b){b.classList.remove('on');b.setAttribute('aria-selected','false');});}else{show('h1');}});}
function openAcc(){document.querySelectorAll('details.v6acc').forEach(function(d){d.setAttribute('open','');});}
if(prBtn){prBtn.addEventListener('click',function(){openAcc();root.classList.add('v6-print-all');window.print();});window.addEventListener('beforeprint',openAcc);window.addEventListener('afterprint',function(){root.classList.remove('v6-print-all');});}
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="#"]');if(!a)return;var id=a.getAttribute('href').slice(1),el=id&&document.getElementById(id);if(!el)return;var acc=el.closest&&el.closest('details.v6acc');if(acc)acc.setAttribute('open','');var pan=el.closest&&el.closest('.v6panel');if(pan&&!root.classList.contains('v6-show-all')){show(pan.getAttribute('data-v6p'));}});
})();"""
V6ALL_JS = "<script>" + V6ALL_JS_BODY + "</script>"

def _strip_blocks_by_class(html, cls_prefix):
    while True:
        m = re.search(rf'<div class="{cls_prefix}[^"]*"[^>]*>', html)
        if not m: break
        blk = _block(html, m.start())
        html = html[:m.start()] + html[m.start() + len(blk):]
    return html

def _scrub_legacy_labels(html):
    """Remove internal V2/V3/V4/V5 version labels from visible report headings/subtitles."""
    return re.sub(r"(?<![A-Za-z0-9_])V[2-5](?:\.[01])?(?:\s*\+\s*V[2-5](?:\.[01])?)*\s*[·:\-–]?\s*", "", html)

def merge_v6_all(h45, h23, L='en'):
    """Rethought Version 6: 100% of all classic & deep reports organized cleanly under 5 Topic Heads
    (Plain Summary, Charts & Tables, Life Areas & 12 Houses, Timing & Future, Yogas/Doshas & Method)
    with zero V2/V3/V4/V5 labels and collapsible life-area cards to prevent endless scrolling."""
    T = (lambda hi, en: hi) if L == 'hi' else (lambda hi, en: en) if L == 'en' else (lambda hi, en: f'{hi} · {en}')

    # 1. Clean & scope V2+V3 inner body (strip duplicate covers, TOCs, closing disclaimers)
    b_start = h23.find('<body')
    b_open = h23.find('>', b_start) + 1 if b_start >= 0 else 0
    b_end = h23.rfind('</body>')
    v23_inner = h23[b_open:b_end] if b_end > b_open else ''
    for dup_cls in ('cover', 'toc', 'v2toc', 'disc'):
        v23_inner = _strip_blocks_by_class(v23_inner, dup_cls)
    v23_inner = re.sub(r'<nav class="v23nav".*?</nav>', '', v23_inner, flags=re.S)
    v23_inner = re.sub(r'<p class="kv3note">.*?</p>', '', v23_inner, flags=re.S)
    for dup_id in ('glance', 'janma', 'shabdavali', 'paddhati'):
        v23_inner = v23_inner.replace(f'id="{dup_id}"', f'id="v23_{dup_id}"').replace(f'href="#{dup_id}"', f'href="#v23_{dup_id}"')
    v23_inner = _scrub_legacy_labels(v23_inner)
    css23 = ''.join(re.findall(r'<style>(.*?)</style>', h23.split('</head>', 1)[0], re.S))
    css23 = _scope_css(css23, '.v23m')

    # Split v23_inner into Classic Patrika (V3) vs Extended Book (V2) if #partV2 exists
    pv2_i = v23_inner.find('<div class="v23part" id="partV2">')
    if pv2_i >= 0:
        v3_chunk = v23_inner[:pv2_i]
        v2_chunk = re.sub(r'<div class="v23part" id="partV2">.*?</div>', '', v23_inner[pv2_i:], count=1, flags=re.S)
    else:
        v3_chunk, v2_chunk = v23_inner, ''

    # 2. Clean V4+V5 nav & scrub legacy labels from partA/partB
    h45 = re.sub(r'<nav class="v45nav".*?</nav>', '', h45, count=1, flags=re.S)
    pa_i = h45.find('<div class="v45part" id="partA">')
    pb_i = h45.find('<div class="v45part" id="partB">')
    bi = h45.rfind('</body>')
    v4_chunk = _scrub_legacy_labels(h45[pa_i:pb_i]) if (pa_i > 0 and pb_i > pa_i) else ''
    v5_chunk = _scrub_legacy_labels(h45[pb_i:bi]) if (pb_i > 0 and bi > pb_i) else ''
    # Split V5 into Life Houses vs Timing/Years+Yogas+Method at id="years"
    yr_i = v5_chunk.find('id="years"')
    if yr_i > 0:
        yr_sec = v5_chunk.rfind('<div class="sec', 0, yr_i)
        if yr_sec < 0: yr_sec = v5_chunk.rfind('<h2', 0, yr_i)
        v5_life = v5_chunk[:yr_sec] if yr_sec > 0 else v5_chunk
        v5_rest = v5_chunk[yr_sec:] if yr_sec > 0 else ''
    else:
        v5_life, v5_rest = v5_chunk, ''
    g_i = v5_rest.find('id="gems"')
    if g_i < 0: g_i = v5_rest.find('id="checks"')
    if g_i > 0:
        g_sec = v5_rest.rfind('<div class="sec', 0, g_i)
        if g_sec < 0: g_sec = v5_rest.rfind('<h2', 0, g_i)
        v5_timing = v5_rest[:g_sec] if g_sec > 0 else v5_rest
        v5_yogas_end = v5_rest[g_sec:] if g_sec > 0 else ''
    else:
        v5_timing, v5_yogas_end = v5_rest, ''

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
              f'<details class="v6acc"><summary>{T("विस्तृत सरल सार व जन्म-नोट्स खोलें", "Open Extended Plain Overview &amp; Chart Notes")}</summary>{v4_chunk}</details>'
              f'</section>')

    panel2 = (f'<section class="v6panel" data-v6p="h2" id="headCharts">'
              f'<div class="v6part" id="partCharts"><h1>{T("2 · कुंडलियाँ, ग्रह-स्थिति व सत्यापन तालिकाएँ", "2 · Birth Charts, Planetary Tables &amp; Verification")}</h1>'
              f'<p>{T("लग्न, नवमांश, चलित, दशा, अष्टकवर्ग और दोहरे इंजन की सत्यापन तालिका।", "Lagna, Navamsha, Chalit, Dashas, Ashtakavarga, and dual-engine verification.")}</p></div>'
              f'<div class="v23m">{v3_chunk}</div></section>')

    panel3 = (f'<section class="v6panel" data-v6p="h3" id="headLife">'
              f'<div class="v6part" id="partLife"><h1>{T("3 · जीवन के सभी क्षेत्र व 12 भावों का विश्लेषण", "3 · Life Areas &amp; 12-House Deep Analysis")}</h1>'
              f'<p>{T("हर कथन दो शास्त्रीय स्रोतों से जाँचा गया, साथ में जीवन-क्षेत्र अध्याय और व्यावहारिक सुझाव।", "Every reading line source-checked across all 12 houses, paired with complete life-area chapters.")}</p></div>'
              f'<details class="v6acc" open><summary>{T("12 भाव और जीवन-क्षेत्र (गहन विश्लेषण)", "12 Houses &amp; Source-Checked Life Analysis")}</summary>{v5_life}</details>'
              f'<details class="v6acc"><summary>{T("संपूर्ण जीवन-अध्याय व अतिरिक्त तकनीकी संदर्भ", "Complete Life Chapters &amp; Extended Reference")}</summary><div class="v23m">{v2_chunk}</div></details>'
              f'</section>')

    panel4 = (f'<section class="v6panel" data-v6p="h4" id="headTiming">'
              f'<div class="v6part" id="partTiming"><h1>{T("4 · दशाएँ, गोचर और 10-वर्षीय समय-खिड़कियाँ", "4 · Dashas, Transits &amp; 10-Year Timing Windows")}</h1>'
              f'<p>{T("आने वाले वर्षों की मुख्य समय-खिड़कियाँ और दशा-चरण।", "Upcoming 10-year timing windows and planetary period shifts.")}</p></div>'
              f'{v5_timing}</section>')

    panel5 = (f'<section class="v6panel" data-v6p="h5" id="headYogas">'
              f'<div class="v6part" id="partYogas"><h1>{T("5 · योग, दोष, शब्दावली व पद्धति", "5 · Yogas, Doshas, Glossary &amp; Method")}</h1>'
              f'<p>{T("पारंपरिक योग, दोष जाँच, शब्दावली, सीमाएँ और गणना-पद्धति।", "Classical yogas, dosha checks, glossary, limitations, and calculation method.")}</p></div>'
              f'{v5_yogas_end}</section>')

    if pa_i > 0 and bi > pa_i:
        h45 = h45[:pa_i] + tabs + panel1 + panel2 + panel3 + panel4 + panel5 + V6ALL_JS + h45[bi:]
    elif bi > 0:
        h45 = h45[:bi] + tabs + panel1 + panel2 + panel3 + panel5 + V6ALL_JS + h45[bi:]

    # 5. Clean Cover Subtitle & Master TOC (Zero V2/V3/V4/V5 mentions)
    h45 = re.sub(
        r'<div class="t2">.*?</div>',
        f'<div class="t2">{T("V6 · संपूर्ण जन्म-पत्रिका एवं जीवन-विश्लेषण", "Version 6 · Complete Kundali Report")}</div>',
        h45, count=1
    )
    h45 = re.sub(r'<li><span class="n"></span><span class="x"><a href="#partA">.*?</a></span><span class="p"></span></li>', '', h45)
    h45 = re.sub(r'<li><span class="n"></span><span class="x"><a href="#partB">.*?</a></span><span class="p"></span></li>', '', h45)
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

    h45 = _scrub_legacy_labels(h45)
    h45 = h45.replace('</style></head>', css23 + V6ALL_CSS + '</style></head>', 1)
    return h45

def build_html_v6_all(inp, L='en', now=None, computed=None, pages=None):
    h45, R5 = build_html_v45(inp, L, now, computed, pages)
    h23, _ = build_html_v3c(inp, L, now, computed, pages)
    return merge_v6_all(h45, h23, L), R5
