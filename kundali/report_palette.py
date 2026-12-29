"""Distinct accessible colors for report HTML and printing."""
PALETTES = {
    "v6": ("#F5F8FC", "#EAF0F8", "#284B70", "#B0C2D6"),  # mist blue
    "v7": ("#F1F7F3", "#E6F2EC", "#246053", "#AEC7BC"),  # sage
    "v8": ("#FBF6F0", "#F1E7DA", "#74492D", "#CFBAA9"),  # warm parchment
}

def apply_report_palette(html, version):
    paper, tint, accent, border = PALETTES[version]
    css = """
:root{--report-paper:%s;--report-tint:%s;--report-accent:%s;--report-border:%s;--report-ink:#26333D;
  --paper:var(--report-paper);--card:var(--report-tint);--acc:var(--report-accent);--line:var(--report-border);
  --ink:var(--report-ink);--muted:#495763;--gold:var(--report-accent)}
@media screen{
  html,html body{background:var(--report-paper);color:var(--report-ink)}
  body :is(.cover,.v7cover,.dy .cover){background:var(--report-tint);border-color:var(--report-border)}
  body :is(.sec h2,.sec h3,.toc a,.cover h1,.cv-jp,.cv-saujanya .b1,.cv-private,.cover .brand,.v7cover .t1,.v7cover .br,.dy .chapno,h1.khand){color:var(--report-accent)}
  body .cover :is(.f1,.f2,.f3),body :is(.cv-pill,h2.h,h3.dl,.cellh,.dy .whyc){border-color:var(--report-border)}
  body .orn{background:linear-gradient(90deg,transparent,var(--report-border),var(--report-accent),var(--report-border),transparent)}
  body table th{background:var(--report-tint);color:var(--report-ink);border-color:var(--report-border)}
  body table td{border-color:var(--report-border)}
  body :is(h2.h .n,.gbadge,.v7grid th,.v7pb th,.icsbtn){background:var(--report-accent);color:#fff;border-color:var(--report-accent)}
  body :is(.sujhav,.verdict){background:var(--report-tint);border-color:var(--report-border);color:var(--report-ink)}
  body .sujhav .l{color:var(--report-accent)}
  body a:focus-visible,body button:focus-visible{outline:2px solid var(--report-accent);outline-offset:3px}
  body table.settings{width:100%%;border-collapse:collapse;table-layout:fixed;max-width:100%%;margin:0 0 1.25rem}
  body table.settings td{padding:.65rem .7rem;vertical-align:top;text-align:left;overflow-wrap:anywhere;border-bottom:1px solid var(--report-border)}
  body table.settings td:first-child{width:39%%;font-weight:650;color:var(--report-accent)}
  body table.settings tr:nth-child(odd){background:var(--report-tint)}
  body table.settings + p,body table.settings + p + p{line-height:1.65;color:var(--report-ink);max-width:75ch}
  body :is(.sec,.card,.hardcard,.settings-box){min-width:0}
  body :is(h1,h2,h3){overflow-wrap:break-word}
}
@media screen and (max-width:640px){
  body :is(.sec,.card,.hardcard,.settings-box){max-width:100%%}
  body table.settings td{padding:.6rem .4rem;font-size:.85rem}
  body table.settings td:first-child{width:42%%}
  body .settings td .bien{white-space:normal}
  body .sec a{overflow-wrap:anywhere}
  body :is(.chart,.cv-chart) svg{max-width:100%%;height:auto}
}
@media print{
  :root{--paper:#fff;--card:#fff;--ink:#151515;--muted:#343434;--line:#aaa;--acc:#262626;--gold:#262626}
  html,body,body :is(.cover,.v7cover,.dy .cover,.sec,.sujhav,.verdict){background:#fff!important;box-shadow:none!important}
  body :is(.cover,.v7cover,.dy .cover,.sujhav,.verdict){border-color:#777!important}
  body .cover :is(.f1,.f2,.f3){border-color:#888!important}
  body table th{color:#151515!important;background:#fff!important;border-color:#777!important}
  body table td{border-color:#aaa!important}
  body :is(.sec h2,.sec h3,.toc a,.cover h1,.cv-jp,.cv-saujanya .b1,.cv-private,.cover .brand,.v7cover .t1,.v7cover .br,.dy .chapno,h1.khand,.sujhav .l){color:#151515!important}
  body :is(h2.h .n,.gbadge){color:#151515!important;background:#fff!important;border:1px solid #777!important}
  body .orn{background:none!important;border-top:1px solid #aaa}
}
""" % (paper, tint, accent, border)
    if version == "v6":
        css += """
@media screen and (max-width:800px){
  html body > .cover{width:auto;height:auto;min-height:0;padding:3.2rem 2rem}
  .cover .in{position:relative;inset:auto}
  .cover .f1{inset:10px}.cover .f2{inset:14px}.cover .f3{inset:18px}
  .cv-jp{font-size:clamp(24px,7vw,38px)}
  .cv-name{font-size:clamp(20px,5.8vw,28px);overflow-wrap:anywhere}
  .cv-badges{flex-wrap:wrap}
  .cv-chart{max-width:100%}
  .cv-chart svg{max-width:100%;height:auto}
  .cv-saujanya{max-width:100%;margin-top:1.5rem}
}
"""
    return html.replace("</head>", f'<style id="report-palette">{css}</style></head>', 1)
