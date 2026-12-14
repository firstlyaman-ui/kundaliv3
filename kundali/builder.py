"""The one place every paid report is built.

The three products stay separate (people buy them separately):
  v6  Complete Kundali  (kundali.combined.merge)
  v7  Life Book         (kundali.books.build)
  v8  Life Diary        (kundali.books.build)
Every route that needs a report (the reader, the PDF, the calendar) calls make_report, so language handling and
the list of products live here once instead of being repeated at each route."""
import re

from .combined.merge import build_html_v6_all
from .books.build import build_lifebook, build_diary

BUILD = {"v6": build_html_v6_all, "v7": build_lifebook, "v8": build_diary}
BOOKS = {"v7", "v8"}   # the books take the life questions and write Hinglish themselves
LANGS = {"en", "hi", "bi", "hl"}


def html_to_hinglish(html: str) -> str:
    """Turn visible Devanagari text in a report into conversational Hinglish, leaving tags, styles, scripts and
    SVG untouched."""
    from .v7.authentic import hi_to_hinglish
    parts = re.split(r'(<style\b[^>]*>.*?</style>|<script\b[^>]*>.*?</script>|<[^>]+>)', html, flags=re.S | re.I)
    for i in range(0, len(parts), 2):
        if parts[i] and re.search(r'[ऀ-ॿ]', parts[i]):
            parts[i] = hi_to_hinglish(parts[i])
    out = ''.join(parts)
    return re.sub(r'<html\s+lang="hi"', '<html lang="en"', out, count=1)


def make_report(ver: str, inp, L: str, now, comp, pages=None):
    """Build one report. Returns (html, result) exactly as the product's own builder does.

    ver must already be a sold product (pay.canon). For the Complete Kundali, Hinglish is made from the Hindi
    report; the two books write Hinglish themselves."""
    if ver not in BUILD:
        raise ValueError(f"unknown report {ver!r}")
    convert = (L == "hl" and ver not in BOOKS)
    build_L = "hi" if convert else L
    fn = BUILD[ver]
    from .v7.tech import calc_context
    with calc_context(inp.get("v7_calc") if ver in BOOKS else None):
        html, R = fn(inp, build_L, now, comp, pages) if pages is not None else fn(inp, build_L, now, comp)
    if convert:
        html = html_to_hinglish(html)
    from .minimal import minimal
    return minimal(ver, html), R


def make_preview(ver, inp, L, now, comp):
    """Only render public sections. Private chapters and calendar never enter the response."""
    from .v7.tech import calc_context
    with calc_context(inp.get("v7_calc") if ver in BOOKS else None):
        if ver == "v6":
            from .report import build_html
            from .combined.merge import V6_PRINT_CSS, V6_TYPE_CSS, customer_words
            html, _ = build_html(inp, "hi" if L == "hl" else L, now, comp, preview=True)
            html = customer_words(html.replace("</head>", f"<style>{V6_PRINT_CSS}{V6_TYPE_CSS}</style></head>", 1))
            from .minimal import minimal
            return minimal("v6", html_to_hinglish(html) if L == "hl" else html)
        from .books.base import prepare
        from .books import lifebook, diary
        book = {"v7": lifebook, "v8": diary}[ver]
        prepared, E, F, R = prepare(inp, L, now, comp)
        from .minimal import minimal
        return minimal(ver, book.render(prepared, L, now, E, F, R, preview=True))
