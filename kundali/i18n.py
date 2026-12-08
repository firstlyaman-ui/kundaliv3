"""Post-render translation of the fixed classic template text (labels, table heads, library notes) for en / bi.
Text produced by the interpretation engine is already native per language and is marked <span class="gen"> - it is skipped here."""
import re, html as _h
DEV=re.compile(r'[\u0900-\u097F]')
VOID={'br','img','meta','link','input','hr','col','wbr','source','area','base','path','circle','line','rect','polygon','polyline','ellipse','stop','use'}
TOK=re.compile(r'(<!--.*?-->|<[^>]+>)',re.S)
ALLOW={'॥ श्री गणेशाय नमः ॥','॥ शुभमस्तु ॥','ॐ','जननी जन्म सौख्यानां वर्धनी कुल सम्पदाम्।','पदवी पूर्व पुण्यानां लिख्यते जन्म पत्रिका॥'}
EXTRA_CSS='''.bien{display:block;font-family:Mukta,'Segoe UI',sans-serif;font-size:.9em;color:#5b4a42;font-weight:400;font-style:normal;line-height:1.45}
h1 .bien,h2 .bien,h3 .bien,h4 .bien,.gh .bien,.cv-jp .bien,.cv-name .bien{font-size:.62em;color:#7a5a4a}
.toc .bien,.st .bien,th .bien,.kv .bien,.cv-pill .bien,.when .bien,.lifebar .bien,.legend .bien{display:inline;margin-left:.35em}
.toc .bien:before,.kv .bien:before,th .bien:before{content:"· "}
.bil{font-family:Mukta,sans-serif;font-size:.86em;color:#6b5a52;margin-left:.3em;font-weight:400}
.bil:before{content:"· "}
td .bil,th .bil{display:block;margin-left:0;font-size:.8em;line-height:1.25}
td .bil:before,th .bil:before{content:none}
td.k{width:44%}
'''
def walk(html,fn,skip_gen=True):
    """apply fn(text, ctx) to text nodes outside <style>/<script>/<title> and outside gen spans; ctx: 'svg' inside svg."""
    out=[]; stack=[]
    for part in TOK.split(html):
        if not part: continue
        if part.startswith('<'):
            out.append(part)
            if part.startswith('<!--') or part.startswith('<!'): continue
            m=re.match(r'<\s*(/)?\s*([a-zA-Z0-9:-]+)',part)
            if not m: continue
            close,tag=m.group(1),m.group(2).lower()
            if close:
                while stack:
                    t,_=stack.pop()
                    if t==tag: break
            elif not part.endswith('/>') and tag not in VOID:
                gen=bool(re.search(r'class="[^"]*\bgen\b',part)) or bool(re.search(r'class="[^"]*\bbien\b',part))
                stack.append((tag,gen))
            continue
        tags=[t for t,_ in stack]
        if any(t in ('style','script','title') for t in tags) or (skip_gen and any(g for _,g in stack)):
            out.append(part); continue
        out.append(fn(part,'svg' if 'svg' in tags else ''))
    return ''.join(out)
def collect(html):
    found=[]
    def f(t,ctx):
        if DEV.search(t): found.append((ctx,_h.unescape(t).strip()))
        return t
    walk(html,f); return found
from .i18n_dict import tr_text, EN_PAGE
def translate(html,L):
    if L=='hi': return html
    leaks=[]
    def f(t,ctx):
        if not DEV.search(t): return t
        raw=_h.unescape(t); s=raw.strip()
        if s in ALLOW: return t
        lead=raw[:len(raw)-len(raw.lstrip())]; trail=raw[len(raw.rstrip()):]
        if L=='bi' and ctx=='svg': return t
        en=tr_text(s,svg=(ctx=='svg'))
        if DEV.search(en): leaks.append(s)
        if L=='en': return lead+_h.escape(en,quote=False)+trail
        # bilingual: keep Hindi, add English unless the node is only a date / number
        if en==s or not re.search(r'[A-Za-z]{3,}',re.sub(r'\b(January|February|March|April|May|June|July|August|September|October|November|December|hrs|yrs?|m|d)\b','',en)):
            return t
        return lead+t.strip()+f'<span class="bil">{_h.escape(en,quote=False)}</span>'+trail
    out=walk(html,f)
    translate.leaks=leaks
    return out
def page_css(css,L):
    if L=='hi': return css
    for hi,en in EN_PAGE:
        css=css.replace(hi,en if L=='en' else f'{hi} · {en}' if hi in ('खंड 1 · जन्म पत्रिका','खंड 2 · कुंडली फल','खंड 3 · तकनीकी परिशिष्ट') else en)
    return css
