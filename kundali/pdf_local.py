"""Local-only (box) PDF build with two-pass TOC page numbers via headless Chrome.
Not used on Vercel (no Chrome there; the web app prints client-side)."""
import re,os,tempfile
from .report import build_html
from .render_v3 import print_pdf, locate_pages
from .i18n_dict import tr_text

def open_details_for_print(html):
    """Headless Chrome --print-to-pdf does not fire beforeprint; open <details> in the HTML."""
    def repl(m):
        tag = m.group(0)
        if re.search(r'(?<![\w-])open(?![\w-])', tag, flags=re.I):
            return tag
        return tag[:-1] + " open>"
    return re.sub(r"<details\b[^>]*>", repl, html, flags=re.I)
def _key_titles(R,L):
    out=[('glance','एक नज़र में')]+[(k,re.sub('<[^>]+>','',t)) for _,k,t in R.TOC]
    if L=='en': out=[(k,tr_text(t) or t) for k,t in out]
    return out
def build_pdf(inp,L,now,comp,out_pdf,max_pass=4,ver='v3',head_extra='',builder=None):
    d=tempfile.mkdtemp(); hp=os.path.join(d,'r.html'); pages={}
    if builder is not None:   # combined versions (V2, V3, V4+V5) and V7: one pass, contents link to the sections
        html,R=builder(inp,L,now,comp)
        if head_extra: html=html.replace('</head>',head_extra+'</head>',1)
        html=open_details_for_print(html)
        open(hp,'w').write(html); print_pdf(hp,out_pdf)
        return None,[],html
    if ver=='v5':   # current V5 format: contents page with page numbers (two-pass)
        from .v5.report_v5full import build_html_v5full as _b
        for i in range(max_pass):
            html,R=_b(inp,L,now,comp,pages)
            if head_extra: html=html.replace('</head>',head_extra+'</head>',1)
            open(hp,'w').write(html); print_pdf(hp,out_pdf)
            p2,n=locate_pages(out_pdf,R.toc_titles,start=2)
            if p2==pages: break
            pages=p2
        return n,[k for k,_ in R.toc_titles if k not in p2],html
    if ver == 'v3orig':
        from .v3orig.report import build_html as _b
        from .v3orig.i18n_dict import tr_text as _tr
        def _kt(R,L):
            out=[('glance','एक नज़र में')]+[(k,re.sub('<[^>]+>','',t)) for _,k,t in R.TOC]
            if L=='en': out=[(k,_tr(t) or t) for k,t in out]
            return out
        for i in range(max_pass):
            html,R=_b(inp,L,now,comp,pages)
            if head_extra: html=html.replace('</head>',head_extra+'</head>',1)
            open(hp,'w').write(html); print_pdf(hp,out_pdf)
            p2,n=locate_pages(out_pdf,_kt(R,L),start=3)
            if p2==pages: break
            pages=p2
        missing=[k for k,_ in _kt(R,L) if k not in p2]
        return n,missing,html
    if ver in ('v2','v21'):   # V2 / V2.1: one pass (contents link to the chapters; page numbers are in the page footer)
        from .v2.report_v2 import build_html_v2 as _b2, build_html_v21 as _b21
        html,R=(_b2 if ver=='v2' else _b21)(inp,L,now,comp)
        if head_extra: html=html.replace('</head>',head_extra+'</head>',1)
        open(hp,'w').write(html); print_pdf(hp,out_pdf)
        return None,[],html
    if ver in ('v4','v5classic'):   # V4 and the earlier V5 layout have no page-numbered contents page: one pass
        if ver=='v5classic':
            from .v5.report_v5 import build_html_v5 as _b
        else:
            from .v4.report_v4 import build_html_v4 as _b
        html,R=_b(inp,L,now,comp)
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
