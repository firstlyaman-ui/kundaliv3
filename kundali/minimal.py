"""Minimal look for every report: white page, dark text, one accent colour, thin grey rules, no ornaments.

Applied once, in builder.make_report and builder.make_preview, after a product has been built, so the three products
keep their own content and code. It removes only decoration (invocation verse, Om mark, cover frames, closing
blessing); it never removes a reading, a table or a date."""
import re

ACC = "#7A1B2E"     # the one accent colour (headings' rule, links); 8.6:1 on white
INK = "#1A1A1A"
MUTED = "#555555"   # 7.5:1 on white
LINE = "#DDDDDD"

_COMMON = f"""
html,body{{background:#fff!important;color:{INK}!important}}
a{{color:{ACC}}}
.small,.cap,small,figcaption,.fn,.bien{{color:{MUTED}!important}}
table{{border-collapse:collapse}}
table td,table th{{border-color:{LINE}!important}}
table th{{background:#F5F5F5!important;color:{INK}!important}}
"""

BOOK_CSS = _COMMON + f"""
:root{{--paper:#fff;--card:#fff;--line:{LINE};--acc:{ACC};--ink:{INK};--muted:{MUTED};--gold:{MUTED}}}
h1,h2,h3{{color:{INK}!important}}
h2.h{{border-bottom:1px solid {LINE}!important}}
.card{{background:#fff!important;border:0!important;border-left:2px solid {LINE}!important;border-radius:0!important;padding:1mm 0 1mm 4mm!important}}
.pill{{background:#F2F2F2!important;color:{INK}!important;border-radius:3px!important}}
.cover .brand{{color:{MUTED}!important}}
@media screen{{.cover{{min-height:0!important;height:auto!important;padding:10mm 0 6mm!important}}}}
"""

V6_CSS = _COMMON + f"""
.cover,.pg-front,.pg-jp,.pg-phal,.pg-tech{{background:#fff!important}}
.cover{{border:0!important;box-shadow:none!important}}
.cover .f1,.cover .f2,.cover .f3,.orn{{display:none!important}}
.cv-jp,.cv-name,h1,h2,h2.h,h3,.khand,.khandsub{{color:{INK}!important}}
h2.h{{border-bottom:1px solid {LINE}!important}}
h2.h::before,h2.h::after{{display:none!important}}
.cv-strip,.cv-date,.cv-saujanya .s,.cv-saujanya .b2,.cv-private{{color:{MUTED}!important}}
.cv-saujanya{{border-top:1px solid {LINE}!important}}
.cv-pill,.gbadge{{background:#fff!important;border:1px solid {LINE}!important;color:{INK}!important}}
.howto,.saral,.sujhav,.verdict,.caution,.warn,.ok,.kv,.phase,.why,.legend,.settings-box{{background:#fff!important;box-shadow:none!important}}
.howto,.saral,.sujhav,.verdict,.caution,.warn,.ok,.phase,.why{{border:0!important;border-left:2px solid {LINE}!important;border-radius:0!important}}
.toc a,.toc span{{color:{INK}!important}}
.cv-chart svg rect,.charts svg rect{{fill:#fff!important;stroke:#999!important;stroke-width:1.2!important}}
"""


def _strip_v6(html: str) -> str:
    # cover blessing and Om mark
    html = re.sub(r'<div class="cv-ganesh">.*?</div>', '', html, flags=re.S)
    html = re.sub(r'<div class="cv-om">.*?</svg>\s*</div>', '', html, flags=re.S)
    # invocation verse, its meaning line and the "Invocation" heading; the "How to read" box stays
    html = re.sub(r'<div class="shloka-box">.*?</div></div>\s*', '', html, flags=re.S)
    html = re.sub(r'<p style="text-align:center;font-family:Mukta[^"]*">.*?</p>\s*', '', html, count=1, flags=re.S)
    html = re.sub(r'<h2 class="h c" id="mangal">.*?</h2>', '<span id="mangal"></span>', html, count=1, flags=re.S)
    # contents entry for the invocation
    html = html.replace('<span class="t">Invocation · How to read this report</span>', '<span class="t">How to read this report</span>', 1)
    html = html.replace('<span class="t">मंगलाचरण · यह पत्रिका कैसे पढ़ें</span>', '<span class="t">यह पत्रिका कैसे पढ़ें</span>', 1)
    # closing blessing
    html = re.sub(r'<div class="shubh">.*?</div>\s*<div class="shubh2">.*?</div>', '', html, flags=re.S)
    return html


def minimal(ver: str, html: str) -> str:
    """Return the report with ornaments removed and the minimal style added last (so it wins)."""
    if ver == "v6":
        html = _strip_v6(html)
        css = V6_CSS
    else:
        css = BOOK_CSS
    return html.replace("</head>", f"<style id=\"minimal\">{css}</style></head>", 1)
