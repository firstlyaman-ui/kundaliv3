"""Local-only (box) PDF build via headless Chrome. Not used on Vercel (no Chrome there; the web app prints client-side).
Only the two live products (Complete Kundali Report and Life Book) are printed; the caller passes the builder."""
import os, re, tempfile
from .render_pdf import print_pdf


def open_details_for_print(html):
    """Headless Chrome --print-to-pdf does not fire beforeprint; open <details> in the HTML."""
    def repl(m):
        tag = m.group(0)
        if re.search(r'(?<![\w-])open(?![\w-])', tag, flags=re.I):
            return tag
        return tag[:-1] + " open>"
    return re.sub(r"<details\b[^>]*>", repl, html, flags=re.I)


def build_pdf(inp, L, now, comp, out_pdf, max_pass=4, ver='v6', head_extra='', builder=None):
    """One pass: the contents page links to the sections and page numbers are in the page footer."""
    if builder is None:
        raise ValueError("build_pdf needs the builder of the product to print (Complete Kundali Report or Life Book)")
    html, R = builder(inp, L, now, comp)
    if head_extra: html = html.replace('</head>', head_extra + '</head>', 1)
    html = open_details_for_print(html)
    with tempfile.TemporaryDirectory() as work:
        hp = os.path.join(work, "r.html")
        with open(hp, "w", encoding="utf-8") as stream:
            stream.write(html)
        print_pdf(hp, out_pdf)
    return None, [], html
