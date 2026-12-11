"""One design system for the three books (and the website uses the same tokens).

Type scale, 6 sizes (print): 9.5pt caption · 11pt body · 13pt h3 · 16pt h2 · 22pt h1 · 32pt cover title.
Colours: every text colour is at least 4.5:1 on the paper colour."""

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;600;700&family=Noto+Sans+Devanagari:wght@400;600;700'
         '&family=Noto+Serif:wght@600;700&family=Noto+Serif+Devanagari:wght@600;700&display=swap" rel="stylesheet">')

CSS = """
:root{--ink:#1F1B16;--muted:#574E45;--paper:#FFFDF8;--card:#F7F1E6;--line:#E4D9C7;--acc:#7A1B2E;--gold:#7E5410;
--good:#1D6640;--good-bg:#E5F1E8;--mix:#6B5310;--mix-bg:#F6EFD6;--hard:#9A3412;--hard-bg:#FBE6DD;
--sans:'Noto Sans','Noto Sans Devanagari',system-ui,sans-serif;--serif:'Noto Serif','Noto Serif Devanagari',Georgia,serif;
--f-cap:9.5pt;--f-body:11pt;--f-h3:13pt;--f-h2:16pt;--f-h1:22pt;--f-cover:32pt}
*{box-sizing:border-box}
html{background:var(--paper)}
body{margin:0 auto;max-width:190mm;padding:8mm 6mm 14mm;color:var(--ink);background:var(--paper);font:400 var(--f-body)/1.6 var(--sans);-webkit-text-size-adjust:100%}
h1,h2,h3{font-family:var(--serif);color:var(--acc);line-height:1.25;margin:0}
h1{font-size:var(--f-h1)}
h2.h{font-size:var(--f-h2);margin:0 0 3mm;padding-bottom:2mm;border-bottom:2px solid var(--line)}
h3,h3.s{font-size:var(--f-h3);margin:5mm 0 2mm}
p{margin:0 0 2.6mm}
ul,ol{margin:0 0 3mm;padding-left:6mm}li{margin:0 0 1.4mm}
a{color:var(--acc)}
.small,.cap,figcaption,small{font-size:var(--f-cap);color:var(--muted)}
.bien{display:block;color:var(--muted);margin-top:1mm}
.sec{margin:0 0 9mm}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:4.5mm 5mm;margin:0 0 4mm;break-inside:avoid}
.card>h3:first-child{margin-top:0}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:4mm}
@media (max-width:640px){.grid2{grid-template-columns:1fr}body{padding:5mm 4mm 12mm}}
.pill{display:inline-block;font:700 var(--f-cap)/1.2 var(--sans);padding:1.2mm 2.6mm;border-radius:999px;white-space:nowrap;vertical-align:middle}
.lv-very-strong,.lv-strong,.t-good,.m-strong{background:var(--good-bg);color:var(--good)}
.lv-mixed,.t-mixed,.m-average{background:var(--mix-bg);color:var(--mix)}
.lv-weak,.lv-hard,.t-hard,.m-weak{background:var(--hard-bg);color:var(--hard)}
.verdict{color:var(--muted)}
.answer{font-size:var(--f-h3);font-family:var(--serif);color:var(--ink);line-height:1.45}
.why li{color:var(--ink)}
.do,.avoid{border-left:3px solid var(--good);padding:1mm 0 1mm 3mm;margin:2mm 0}
.avoid{border-left-color:var(--hard)}
.do b,.avoid b{display:block;font-size:var(--f-cap);text-transform:uppercase;letter-spacing:.04em}
.do b{color:var(--good)}.avoid b{color:var(--hard)}
table.t{width:100%;border-collapse:collapse;margin:0 0 4mm;font-size:var(--f-body)}
table.t th{font:700 var(--f-cap) var(--sans);text-align:left;color:var(--muted);border-bottom:2px solid var(--line);padding:1.5mm 2mm}
table.t td{border-bottom:1px solid var(--line);padding:2mm;vertical-align:top}
table.t tr.now td{background:var(--card);font-weight:600}
.cover{min-height:60vh;display:flex;flex-direction:column;justify-content:center;text-align:center;padding:10mm 0;border-bottom:2px solid var(--line);margin-bottom:9mm}
.cover .brand{font:700 var(--f-cap) var(--sans);letter-spacing:.18em;text-transform:uppercase;color:var(--gold)}
.cover h1{font-size:var(--f-cover);margin:5mm 0 3mm}
.cover .who{font-size:var(--f-h3);font-family:var(--serif);color:var(--ink)}
.cover .meta{color:var(--muted);margin-top:2mm}
.cover .line{max-width:120mm;margin:7mm auto 0;color:var(--ink)}
.hardcard{border-radius:14px;padding:5mm;margin:0 0 4mm;border:1px solid var(--line);break-inside:avoid}
.hardcard.l0{background:var(--good-bg)}.hardcard.l1{background:var(--mix-bg)}.hardcard.l2{background:var(--hard-bg)}
.hardcard .big{font:700 var(--f-h2) var(--serif);color:var(--ink)}
.hardcard .until{font-weight:700}
.chart{display:flex;justify-content:center;margin:2mm 0 4mm}.chart svg{max-width:260px;height:auto}
.months{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm}
@media (max-width:640px){.months{grid-template-columns:repeat(2,1fr)}}
.months .m{border:1px solid var(--line);border-radius:10px;padding:3mm;break-inside:avoid}
.months .m b{display:block;font-family:var(--serif)}
.nums{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm;margin:0 0 4mm}
.nums div{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:3mm;text-align:center}
.nums .n{font:700 var(--f-h1) var(--serif);color:var(--acc);display:block}
.toc ol{columns:2;column-gap:8mm}@media (max-width:640px){.toc ol{columns:1}}
.fb label{display:flex;gap:3mm;align-items:flex-start;margin:1.5mm 0;padding:1.5mm 0;min-height:32px}.fb input[type=checkbox]{width:22px;height:22px;flex:none;margin:0;accent-color:var(--acc)}
@media (max-width:420px){table.t{font-size:calc(var(--f-body) * .92)}table.t th,table.t td{padding:1.5mm 1.2mm;overflow-wrap:anywhere}}
.icsbtn,button.icsbtn{display:inline-block;font:700 var(--f-body) var(--sans);color:#fff;background:var(--acc);border:0;border-radius:999px;padding:2.5mm 5mm;text-decoration:none;cursor:pointer;min-height:44px}
.note{border-left:3px solid var(--gold);padding-left:3mm;color:var(--ink)}
@page{size:A4;margin:14mm 13mm 16mm}
@media print{body{max-width:none;padding:0}.sec{break-before:auto}h2.h{break-after:avoid}h3{break-after:avoid}.icsbtn,.fb button{display:none}.cover{min-height:240mm;break-after:page}}
"""


def page(title, body, lang='en', script=''):
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{title}</title>{FONTS}<style>{CSS}</style></head><body>{body}'
            + (f'<script>{script}</script>' if script else '') + '</body></html>')
