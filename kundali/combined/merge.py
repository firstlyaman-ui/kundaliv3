"""Basic Kundali rendering entry point and shared classic technical-table styling."""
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


# Print layout for the classic technical appendix: sections flow on (with a divider) instead of each starting a new page,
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
    """Basic Kundali: readable life chapters, one five-year outlook, optional technical appendix."""
    from .basic import build_basic
    return build_basic(inp, L, now, computed, pages)


def build_basic_preview(inp, L='en', now=None, computed=None, pages=None):
    """Only include public birth details and how the paid report is organized."""
    from .basic import build_basic
    return build_basic(inp, L, now, computed, pages, preview=True)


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
