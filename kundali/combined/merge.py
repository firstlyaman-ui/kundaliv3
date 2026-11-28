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
def build_html_v3c(inp, L='en', now=None, computed=None, pages=None):
    from ..report import build_html as b_new
    from ..v3orig.report import build_html as b_orig
    hn, R = b_new(inp, L, now, computed, pages)
    ho, _ = b_orig(inp, L, now, computed, pages)
    return merge_v3(hn, ho), R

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

V45_CSS = """.v45part{margin:10mm 0 4mm;padding:4mm 5mm;border-radius:3mm;background:#5E1224;color:#fff;break-before:page}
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
    partA = (f'<div class="v45part" id="partA"><h1>{T("भाग A · आसान भाषा में सार", "Part A · Simple summary in plain words")}</h1>'
             f'<p>{T("V4 पद्धति: बिना कठिन शब्दों के, आपकी कुंडली का सार और आने वाले 5 साल।", "V4 method: your chart without jargon, with a 5-year outlook.")}</p></div>'
             f'<div class="v45s">{front}{phal}</div>')
    partB = (f'<div class="v45part" id="partB"><h1>{T("भाग B · पूरी विस्तृत रिपोर्ट", "Part B · The full detailed report")}</h1>'
             f'<p>{T("V5 पद्धति: हर कथन दो स्रोतों से जाँचा गया, सभी 12 भाव, 10 साल की समय-खिड़कियाँ, शब्दावली और पद्धति।", "V5 method: every reading line source-checked, all 12 houses, 10-year timing windows, glossary and method.")}</p></div>')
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
