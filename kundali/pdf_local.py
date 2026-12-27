"""Local-only (box) PDF build with two-pass TOC page numbers via headless Chrome.
Not used on Vercel (no Chrome there; the web app prints client-side)."""
import re,os,tempfile
from .report import build_html
from .render_v3 import print_pdf, locate_pages
from .i18n_dict import tr_text
def _key_titles(R,L):
    out=[('glance','एक नज़र में')]+[(k,re.sub('<[^>]+>','',t)) for _,k,t in R.TOC]
    if L=='en': out=[(k,tr_text(t) or t) for k,t in out]
    return out
def build_pdf(inp,L,now,comp,out_pdf,max_pass=4,ver='v3',head_extra=''):
    with tempfile.TemporaryDirectory() as d:
        return _build_pdf(d,inp,L,now,comp,out_pdf,max_pass,ver,head_extra)

def _build_pdf(d,inp,L,now,comp,out_pdf,max_pass=4,ver='v3',head_extra=''):
    hp=os.path.join(d,'r.html'); pages={}
    if ver=='v4':   # V4 has no page-numbered contents page: one pass
        from .v4.report_v4 import build_html_v4
        html,R=build_html_v4(inp,L,now,comp)
        if head_extra: html=html.replace('</head>',head_extra+'</head>',1)
        open(hp,'w').write(html); print_pdf(hp,out_pdf)
        return None,[],html
    for i in range(max_pass):
        html,R=build_html(inp,L,now,comp,pages)
        open(hp,'w').write(html); print_pdf(hp,out_pdf)
        p2,n=locate_pages(out_pdf,_key_titles(R,L),start=3)
        if p2==pages: break
        pages=p2
    missing=[k for k,_ in _key_titles(R,L) if k not in p2]
    return n,missing,html
