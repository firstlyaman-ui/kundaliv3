"""Two essential birth charts for the reader, rendered from the same calculated Chart."""
from html import escape
from ..engine import AB_HI
from ..heads import chart_items_std
from ..render_pdf import north_chart_std

AB_EN = {'Sun':'Su','Moon':'Mo','Mars':'Ma','Mercury':'Me','Jupiter':'Ju','Venus':'Ve',
         'Saturn':'Sa','Rahu':'Ra','Ketu':'Ke','Asc':'As'}
EN_LABELS = {AB_HI[p]: label for p,label in AB_EN.items()}

BIRTH_CHART_CSS = """
.birth-charts{margin:15px 0 22px;text-align:center}
.birth-charts h2{font-size:17px;line-height:1.3;margin:0 0 10px}
.birth-chart-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;align-items:start}
.birth-chart-grid figure{margin:0;min-width:0}
.birth-chart-grid.single-chart{grid-template-columns:minmax(0,1fr);max-width:340px;margin:auto}
.birth-chart-grid svg{width:100%;height:auto;max-width:340px}
.birth-chart-grid figcaption{font-size:14px;font-weight:600;line-height:1.4;margin-top:5px}
.birth-charts .chart-note{font-size:12px;line-height:1.45;margin:8px auto 0;max-width:680px}
@media screen and (max-width:540px){.birth-chart-grid{grid-template-columns:minmax(0,1fr);gap:12px}}
@media print{.birth-charts{margin:3mm 0 4mm;break-inside:avoid}
.birth-chart-grid{gap:6mm}.birth-chart-grid svg{width:100%;max-width:72mm}
.birth-charts h2{font-size:13pt}.birth-chart-grid figcaption{font-size:10pt}
.birth-charts .chart-note{font-size:9pt}}
"""

def render_birth_charts(c, lang='en', child=False):
    """D1 and D9 only; chart sign/house placements are derived from the verified chart.

    The drawings use the existing traditional North Indian chart geometry,
    avoiding a different calculation or a new interpretation.
    """
    def t(hi,en):
        return escape(hi if lang=='hi' else f'{hi} · {en}' if lang=='bi' else en)
    figures = []
    choices = [(1,'जन्म कुंडली (D1)','Birth chart (D1)')]
    if not child: choices.append((9,'नवांश कुंडली (D9)','Navamsa (D9)'))
    for n, hi, en in choices:
        base, items = chart_items_std(c,n,ref='Asc',deg=(n==1),markers=False)
        if lang != 'hi':
            items = {house:[(EN_LABELS.get(label,label),colour,degree)
                            for label,colour,degree in group]
                     for house,group in items.items()}
        title = t(hi,en)
        svg = north_chart_std(base,items,w=330,h=330,deg=(n==1),fs=13 if n==1 else 15,numfs=11)
        svg = svg.replace('<svg ',f'<svg role="img" aria-label="{title}" data-chart="D{n}" ',1)
        svg = svg.replace('#FFF9E6','#f6f7f3').replace('#D9731A','#577365').replace('#5E1224','#476759')
        figures.append(f'<figure>{svg}<figcaption>{title}</figcaption></figure>')
    legend_hi='ल लग्न, सू सूर्य, चं चंद्र, मं मंगल, बु बुध, गु गुरु, शु शुक्र, श शनि, रा राहु, के केतु। अंक राशियों के क्रमांक हैं।'
    legend_en='As Ascendant, Su Sun, Mo Moon, Ma Mars, Me Mercury, Ju Jupiter, Ve Venus, Sa Saturn, Ra Rahu, Ke Ketu. Numbers identify zodiac signs.'
    legend = escape(legend_hi if lang=='hi' else legend_en)
    heading = t("मुख्य जन्म कुंडली","Essential birth chart") if child else t("जन्म की मुख्य कुंडलियाँ","Essential birth charts")
    return (f'<section id="birth-charts" class="birth-charts"><h2>{heading}</h2>'
            f'<div class="birth-chart-grid{" single-chart" if child else ""}">{"".join(figures)}</div><p class="chart-note">{legend}</p></section>')
