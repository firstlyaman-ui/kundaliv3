"""Report design layer (reusable): janam-patri look.
Red rounded frame + gold hairline on every page (via @page background SVG), ॐ medallion header (margin box),
named pages per खंड for the running section title, footer with brand name / page / classic / PRIVATE.
Fixed planet colours, North-Indian chart with degrees and (व)/(अ) markers, Sudarshan wheel, key-value lists."""
import subprocess, re, math, urllib.parse
from pathlib import Path
VERSION='classic'
MAROON='#5E1224'; RED='#A31B1B'; FRAME='#C62828'; SAFF='#D9731A'; GOLD='#B8902F'; CREAM='#FFF9E6'; INK='#1E1410'; PEACH='#FDEBD3'
PAST='#8A7D74'; PRES='#D9731A'; FUT='#2E6B5E'
PCOL={'Sun':'#C62828','Moon':'#6D4C41','Mars':'#D32F2F','Mercury':'#2E7D32','Jupiter':'#EF6C00','Venus':'#C2185B','Saturn':'#1565C0','Rahu':'#5D4037','Ketu':'#795548','Asc':MAROON}
M_TOP,M_SIDE,M_BOT=24,17,20   # page margins (mm)
def _frame_uri():
    svg=(f'<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">'
         f'<rect x="7" y="9" width="196" height="280" rx="5" fill="none" stroke="{FRAME}" stroke-width="0.75"/>'
         f'<rect x="8.4" y="10.4" width="193.2" height="277.2" rx="4" fill="none" stroke="{GOLD}" stroke-width="0.22"/>'
         f'<line x1="14" y1="20.6" x2="94" y2="20.6" stroke="{GOLD}" stroke-width="0.3"/><line x1="116" y1="20.6" x2="196" y2="20.6" stroke="{GOLD}" stroke-width="0.3"/>'
         f'<line x1="14" y1="279.5" x2="196" y2="279.5" stroke="{GOLD}" stroke-width="0.3"/></svg>')
    return 'data:image/svg+xml;utf8,'+urllib.parse.quote(svg)
PAGES={'front':'आरंभ','jp':'खंड 1 · जन्म पत्रिका','phal':'खंड 2 · कुंडली फल','tech':'खंड 3 · तकनीकी परिशिष्ट'}
def css(person_hdr,brand_hi='kundali.lifebook'):
    side=lambda txt:f'content:"{txt}"; font:600 9.6pt Martel, serif; color:{RED}; vertical-align:bottom; padding-bottom:4.2mm;'
    named=''.join(f'@page {k} {{ @top-right {{ {side(v)} }} }}\n' for k,v in PAGES.items())
    return f"""
@page {{ size:A4; margin:{M_TOP}mm {M_SIDE}mm {M_BOT}mm {M_SIDE}mm; background:url("{_frame_uri()}") no-repeat -{M_SIDE}mm -{M_TOP}mm/210mm 297mm;
  @top-left {{ content:"{person_hdr}"; font:700 9.8pt Martel, serif; color:{INK}; vertical-align:bottom; padding-bottom:4.2mm; }}
  @top-center {{ content:"ॐ"; font:800 15pt Martel, serif; color:{MAROON}; width:11mm; height:11mm; border:1.3pt solid {GOLD}; outline:0.6pt solid {FRAME}; border-radius:50%; background:#fff; text-align:center; vertical-align:middle; margin-top:3.3mm; margin-bottom:9.6mm; line-height:1 }}
  @top-right {{ {side('')} }}
  @bottom-left {{ content:"{brand_hi}"; font:600 8.8pt Martel, serif; color:{MAROON}; vertical-align:top; padding-top:2.6mm }}
  @bottom-center {{ content:"पृष्ठ " counter(page) " / " counter(pages); font:600 9pt Mukta, sans-serif; color:{MAROON}; vertical-align:top; padding-top:2.6mm }}
  @bottom-right {{ content:"निजी पत्रिका · PRIVATE · {VERSION}"; font:700 8.6pt Mukta, sans-serif; color:{SAFF}; letter-spacing:0.6pt; vertical-align:top; padding-top:2.6mm }} }}
{named}
@page cover {{ margin:0; background:none; @top-left{{content:none}} @top-center{{content:none;border:none;outline:none;background:none}} @top-right{{content:none}} @bottom-left{{content:none}} @bottom-center{{content:none}} @bottom-right{{content:none}} }}
html{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{margin:0;font-family:'Noto Serif Devanagari',Martel,serif;font-size:11.6pt;line-height:1.66;color:{INK};background:transparent}}
.pg-front{{page:front}} .pg-jp{{page:jp}} .pg-phal{{page:phal}} .pg-tech{{page:tech}}
.pb{{break-before:page}}
/* cover */
.cover{{page:cover;width:210mm;height:296.5mm;box-sizing:border-box;position:relative;overflow:hidden;background:#FFFDF6;break-after:page}}
.cover .f1{{position:absolute;inset:7mm;border:2.2pt solid {FRAME};border-radius:6mm}}
.cover .f2{{position:absolute;inset:9.6mm;border:0.8pt solid {GOLD};border-radius:4.5mm}}
.cover .f3{{position:absolute;inset:11.4mm;border:0.4pt solid {GOLD};border-radius:3.6mm}}
.cover .in{{position:absolute;inset:15mm 16mm;text-align:center;display:flex;flex-direction:column;align-items:center}}
.cv-ganesh{{font-family:Martel,serif;font-weight:800;font-size:17pt;color:{RED};letter-spacing:1pt;margin-top:1mm}}
.cv-om{{margin-top:2mm}}
.cv-jp{{font-family:Martel,serif;font-weight:900;font-size:33pt;color:{MAROON};line-height:1.2;margin-top:2mm}}
.cv-name{{font-family:Martel,serif;font-weight:800;font-size:22pt;color:{INK};margin-top:0.5mm}}
.cv-strip{{font-family:Mukta,sans-serif;font-size:12pt;color:{RED};margin-top:2mm;font-weight:600}}
.cv-badges{{margin-top:3mm;display:flex;gap:3mm;justify-content:center;align-items:center}}
.gbadge{{display:inline-flex;align-items:center;justify-content:center;width:19mm;height:19mm;border-radius:50%;background:radial-gradient(circle at 35% 30%,#f6dc93,{GOLD});border:1.4pt solid {MAROON};color:{MAROON};font:800 15pt Mukta,sans-serif;line-height:1;flex-direction:column}}
.gbadge small{{font:700 7pt Mukta,sans-serif;letter-spacing:0.5pt}}
.cv-pill{{display:inline-block;padding:1.4mm 5mm;border:0.9pt solid {GOLD};border-radius:20mm;color:{MAROON};font:600 10.5pt Mukta,sans-serif}}
.cv-chart{{margin-top:3mm}}
.cv-saujanya{{margin-top:auto;padding-top:3mm;border-top:0.8pt solid {GOLD};width:150mm}}
.cv-saujanya .s{{color:{RED};font-size:10.5pt;font-weight:600}}
.cv-saujanya .b1{{font-family:Martel,serif;font-weight:800;font-size:17pt;color:{MAROON};line-height:1.3}}
.cv-saujanya .b2{{font-family:'Playfair Display',serif;font-size:12pt;letter-spacing:2.5pt;color:{GOLD};text-transform:uppercase}}
.cv-date{{font:600 10.5pt Mukta,sans-serif;color:{INK};margin-top:1.5mm}}
.cv-private{{font:800 10pt Mukta,sans-serif;color:{SAFF};letter-spacing:3pt;margin-top:1mm}}
/* headings */
h1.khand{{font-family:Martel,serif;font-weight:900;font-size:21pt;color:{MAROON};text-align:center;margin:1mm 0 0 0;line-height:1.3}}
.khandsub{{text-align:center;color:{RED};font-size:10.5pt;margin:0 0 1mm 0}}
.orn{{height:2.4pt;background:linear-gradient(90deg,transparent,{GOLD},{FRAME},{GOLD},transparent);margin:1.5mm 25mm 4mm 25mm}}
h2.h{{font-family:Martel,serif;font-weight:800;font-size:14.6pt;color:{MAROON};margin:5mm 0 2mm 0;padding:0 0 1mm 0;border-bottom:1.2pt solid {FRAME};break-after:avoid;line-height:1.35;display:flex;align-items:baseline;gap:2.5mm}}
.sec.keep{{break-inside:avoid;display:flow-root}} h3{{break-after:avoid}} p.formal{{orphans:2;widows:2}}
.tight table.d td,.tight table.d th{{padding-top:0.55mm!important;padding-bottom:0.55mm!important}}
.tight .phase{{padding:1.3mm 3mm;margin:0 0 1.6mm 0}} .tight .phase p{{line-height:1.42}}
h2.h .n{{display:inline-flex;align-items:center;justify-content:center;min-width:7.5mm;height:7.5mm;border-radius:50%;background:{MAROON};color:#fbe9c6;font:700 9.5pt Mukta,sans-serif;flex:0 0 auto;transform:translateY(-0.4mm)}}
h2.h.c{{justify-content:center;text-align:center}}
h3.s{{font-family:Martel,serif;font-weight:800;font-size:12.2pt;color:{RED};margin:3.2mm 0 1.2mm 0;break-after:avoid;line-height:1.35}}
h3.dl{{font-family:Martel,serif;font-weight:800;font-size:12.4pt;color:{MAROON};text-align:center;text-decoration:underline;text-decoration-color:{GOLD};text-underline-offset:2pt;margin:4mm 0 1.5mm 0;break-after:avoid}}
p{{margin:0 0 2mm 0;text-align:justify}}
.sec{{margin:0 0 3mm 0}}
.formal{{font-size:11.8pt}}
.saral{{break-inside:avoid;background:#F7F1E6;border-left:3.5pt solid {GOLD};border-radius:1.6mm;padding:1.8mm 3.5mm;margin:1.5mm 0 2.4mm 0;font-family:Mukta,sans-serif;font-size:11.4pt;line-height:1.55}}
.saral b.l{{color:#7a5a12;margin-right:1.2mm}}
.sujhav{{break-inside:avoid;background:#FFF3E3;border:0.8pt solid #F0C28F;border-left:4pt solid {SAFF};border-radius:2mm;padding:2.2mm 3.8mm;margin:2mm 0 3mm 0;font-family:Mukta,sans-serif;font-size:11.2pt;line-height:1.55}}
.sujhav .l{{color:{SAFF};font-weight:800;margin-right:1.5mm}}
.caution{{break-inside:avoid;font-family:Mukta,sans-serif;font-size:10pt;color:#5b4a40;border:0.6pt dashed #c9b79a;border-radius:1.5mm;padding:1.2mm 3mm;margin:1.5mm 0 2.5mm 0}}
.verdict{{break-inside:avoid;background:#FBEFEF;border:1pt solid #E2A3A3;border-radius:2mm;padding:2.2mm 4mm;margin:2mm 0;font-weight:700;color:{MAROON}}}
.verdict.ok{{background:#EEF6EF;border-color:#A9D1B0;color:#1F5A2E}}
ol.num{{margin:0 0 2mm 0;padding-left:0;list-style:none;counter-reset:n}}
ol.num>li{{counter-increment:n;margin:0 0 2mm 0;padding-left:8mm;position:relative;break-inside:avoid}}
ol.num>li:before{{content:counter(n) " –";position:absolute;left:0;font-weight:800;color:{MAROON};font-family:Mukta,sans-serif}}
ul.pts{{margin:0 0 2mm 0;padding-left:5.5mm}} ul.pts li{{margin-bottom:1.2mm}}
.small{{font-size:9.4pt;color:#5b4a40}}
.fn{{font-family:Mukta,sans-serif;font-size:9pt;color:#5b4a40;border-top:0.5pt solid #e2cfae;padding-top:1mm;margin-top:1.2mm;line-height:1.45;text-align:left}}
.legend{{font-family:Mukta,sans-serif;font-size:9.2pt;text-align:center;margin:1mm 0 2mm 0;line-height:1.6}}
.legend span{{display:inline-block;margin:0 1.8mm;white-space:nowrap}}
.ldot{{display:inline-block;width:2.8mm;height:2.8mm;border-radius:50%;vertical-align:-0.2mm;margin-right:1mm}}
/* tables */
table.d{{border-collapse:collapse;width:100%;font-family:Mukta,sans-serif;font-size:9.4pt;line-height:1.32;margin:1.2mm 0 2.6mm 0;break-inside:auto}}
table.d th{{background:{PEACH};color:{MAROON};font-weight:700;padding:1.1mm 1.3mm;text-align:center;border-top:1.2pt solid {SAFF};border-bottom:1.2pt solid {SAFF}}}
table.d td{{padding:0.9mm 1.3mm;border-bottom:0.4pt solid #ecdcc3;text-align:center;vertical-align:middle}}
table.d td.l,table.d th.l{{text-align:left}}
table.d tr{{break-inside:avoid}}
table.d tr.now td{{background:#FFE9CC;font-weight:700}}
table.d.big{{font-size:10.4pt}}
.kv{{display:grid;grid-template-columns:1fr 1fr;gap:0 7mm}}
.kv.one{{grid-template-columns:1fr}}
.kvt{{width:100%;border-collapse:collapse;font-family:Mukta,sans-serif;font-size:10pt;line-height:1.42}}
.kvt td{{padding:0.45mm 0.8mm;vertical-align:top}}
.kvt td.k{{color:#3b2a20;white-space:nowrap;width:38%}} .kvt td.c{{width:3mm;color:{RED};font-weight:700;text-align:center}} .kvt td.v{{font-weight:600}}
.kvt td.v.r{{color:{RED}}}
.kvh{{font-family:Martel,serif;font-weight:800;color:{RED};font-size:11.4pt;text-decoration:underline;text-decoration-color:{GOLD};text-underline-offset:2pt;margin:1.5mm 0 1mm 0}}
.charts{{display:grid;gap:3mm;text-align:center;break-inside:avoid}}
.charts.c2{{grid-template-columns:1fr 1fr}} .charts.c3{{grid-template-columns:1fr 1fr 1fr}} .charts.c4{{grid-template-columns:1fr 1fr 1fr 1fr;gap:2.5mm 2mm}}
.cap{{font-family:Martel,serif;font-weight:800;font-size:10.4pt;color:{MAROON};margin-top:0.6mm;line-height:1.3}}
.cap .small{{font-family:Mukta,sans-serif;font-weight:500}}
.capline{{text-align:center;font-family:Mukta,sans-serif;font-weight:600;color:{RED};font-size:10.6pt;margin:0 0 1mm 0}}
.grid3{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:3mm 3mm}}
.grid5{{display:grid;grid-template-columns:repeat(5,1fr);gap:2.2mm 1.6mm}}
.cell{{break-inside:avoid}}
.cellh{{display:flex;justify-content:space-between;align-items:baseline;font-family:Mukta,sans-serif;border-bottom:1pt solid {SAFF};padding-bottom:0.3mm}}
.cellh .p{{font-weight:800;font-size:10.4pt}} .cellh .a{{font-size:8.2pt;color:{RED};font-weight:600}}
table.g{{border-collapse:collapse;width:100%;font-family:Mukta,sans-serif;font-size:8.6pt;line-height:1.3}}
table.g th{{background:{PEACH};color:{MAROON};font-weight:700;padding:0.4mm 0.6mm;text-align:left}}
table.g td{{padding:0.25mm 0.6mm;border-bottom:0.3pt solid #efe2cc;white-space:nowrap}}
table.g tr.now td{{background:#FFE9CC;font-weight:700}}
table.g.pd{{font-size:7.6pt}} table.g.pd td,table.g.pd th{{padding:0.2mm 0.4mm}}
/* front matter */
.mangal{{text-align:center}}
.shloka-box{{margin:6mm auto 4mm auto;width:150mm;border:1.4pt solid {GOLD};outline:0.6pt solid {GOLD};outline-offset:1.4mm;border-radius:3mm;padding:6mm 6mm;background:#FFFBF0}}
.shloka{{font-family:Martel,serif;font-weight:800;color:{RED};font-size:15.5pt;line-height:1.8}}
.src{{font-size:9.4pt;color:#6b5a50;margin-top:1.5mm}}
.howto{{text-align:left;background:#F7F1E6;border-radius:2mm;padding:3mm 5mm;margin-top:5mm;font-family:Mukta,sans-serif;font-size:11pt;line-height:1.55}}
.howto h3{{margin:0 0 1mm 0;font-family:Martel,serif;color:{MAROON};font-size:12.5pt}}
.toc .cols{{display:grid;grid-template-columns:1fr 1fr;gap:0 7mm;margin-top:2mm}}
.toc h3{{font-family:Martel,serif;color:{RED};font-size:11.6pt;margin:2.2mm 0 0.6mm 0;border-bottom:0.8pt solid {GOLD}}}
.toc .row{{display:flex;align-items:baseline;font-family:Mukta,sans-serif;font-size:9.6pt;line-height:1.38}}
.toc .row .t{{flex:0 1 auto}} .toc .row .dots{{flex:1;border-bottom:0.8pt dotted #c9b79a;margin:0 1.4mm;transform:translateY(-2pt)}} .toc .row .p{{font-weight:700;color:{MAROON}}}
.glance{{display:grid;grid-template-columns:1fr 1fr;gap:3mm}}
.gbox{{border:0.8pt solid #e2cfae;border-radius:2mm;padding:2mm 3.5mm;background:#FFFCF5;break-inside:avoid;font-family:Mukta,sans-serif;font-size:10.6pt;line-height:1.5}}
.gbox h4{{margin:0 0 0.8mm 0;font-family:Martel,serif;color:{MAROON};font-size:11.6pt}}
.gk{{display:grid;grid-template-columns:repeat(4,1fr);gap:2mm;margin:2mm 0 3mm 0}}
.gk div{{border:0.8pt solid {GOLD};border-radius:2mm;text-align:center;padding:1.5mm 1mm;background:#FFFBF0;font-family:Mukta,sans-serif;line-height:1.3}}
.gk b{{display:block;font-family:Martel,serif;color:{MAROON};font-size:12.5pt}} .gk span{{font-size:8.8pt;color:#5b4a40}}
.qa{{text-align:center;margin:0 auto;width:150mm}}
.qa .q{{font-family:Martel,serif;font-weight:800;color:{RED};font-size:11.4pt;margin-top:2.4mm}}
.qa .a{{font-family:Mukta,sans-serif;font-size:11.6pt;font-weight:600}}
/* timeline etc. */
.st{{display:inline-block;padding:0.2mm 2mm;border-radius:3mm;color:#fff;font:700 8.6pt Mukta,sans-serif;white-space:nowrap}}
.st.past{{background:{PAST}}} .st.present{{background:{PRES}}} .st.future{{background:{FUT}}}
.lifebar{{display:flex;height:14mm;margin-top:8mm;border-radius:2mm;overflow:hidden;border:0.8pt solid #d9c4a0}}
.lifebar div{{display:flex;align-items:center;justify-content:center;color:#fff;font:700 8.2pt Mukta,sans-serif;text-align:center;line-height:1.1;border-right:0.8pt solid #fff;overflow:hidden}}
.lifeaxis{{position:relative;height:5mm;font:8.2pt Mukta,sans-serif;color:#7a6a5c;margin-bottom:1mm}} .lifeaxis span{{position:absolute;transform:translateX(-50%);white-space:nowrap}}
.lifewrap{{break-inside:avoid}}
.phase{{break-inside:avoid;border:0.8pt solid #eadcc4;border-left:4pt solid var(--c);border-radius:2mm;padding:2mm 3.5mm;margin:0 0 2.5mm 0}}
.phase .hd{{display:flex;justify-content:space-between;align-items:baseline;gap:3mm;margin-bottom:0.6mm;font-family:Mukta,sans-serif}}
.phase .nm{{font-weight:800;color:var(--c);font-size:12.2pt}} .phase .dt{{font-size:9.8pt;color:#5b4a40}}
.phase p{{font-size:11pt;margin:0}}
.vt{{margin:1mm 0 2mm 1mm;padding-left:6mm;border-left:2pt solid #e4d3b6}}
.vt .it{{position:relative;margin:0 0 2.2mm 0;break-inside:avoid}}
.vt .it:before{{content:"";position:absolute;left:-8.4mm;top:1.6mm;width:3.8mm;height:3.8mm;border-radius:50%;background:var(--c);border:1pt solid #fff;box-shadow:0 0 0 0.7pt var(--c)}}
.vt .when{{font-weight:800;color:var(--c);margin-right:2mm;font-family:Mukta,sans-serif}}
.vt .card{{border:0.6pt solid #eadcc4;border-left:3pt solid var(--c);border-radius:1.5mm;padding:1.4mm 2.8mm;font-size:11pt;line-height:1.55}}
.versus{{display:grid;grid-template-columns:1fr 1fr;gap:4mm}}
.versus .box{{border-radius:2mm;padding:2.4mm 3.5mm;break-inside:avoid;font-size:11pt}}
.versus .s{{background:#f8ece9;border:0.8pt solid #e2b9b0}} .versus .o{{background:#eaf3ef;border:0.8pt solid #b7d6ca}}
.versus h4{{margin:0 0 1mm 0;font-family:Martel,serif;font-size:12pt}} .versus ul{{margin:0;padding-left:5mm}} .versus li{{margin-bottom:1.2mm}}
.gv{{break-inside:avoid;border-bottom:0.5pt solid #eadcc4;padding:1.2mm 0 1.6mm 0}}
.gv .gh{{font-family:Mukta,sans-serif;font-weight:800;font-size:11.4pt}}
.gv .gh .m{{font-weight:500;color:#5b4a40;font-size:10pt}}
.gv p{{margin:0.4mm 0 0.6mm 0}}
.gv .sl{{font-family:Mukta,sans-serif;font-size:10.8pt;color:#4a3a2c}}
.gv .sl b{{color:#7a5a12}}
.closing{{background:linear-gradient(135deg,#FFFBF0,#f7ead2);border:1pt solid {GOLD};border-radius:2.5mm;padding:3.5mm 5mm}}
.shubh{{text-align:center;font-family:Martel,serif;font-weight:900;color:{RED};font-size:19pt;margin:7mm 0 1mm 0}}
.shubh2{{text-align:center;font-family:Mukta,sans-serif;font-size:11.5pt;color:{MAROON}}}
.gl{{columns:2;column-gap:7mm;font-family:Mukta,sans-serif;font-size:9.8pt;line-height:1.42}}
.gl div{{break-inside:avoid;margin-bottom:1mm}} .gl b{{color:{MAROON}}}
.ok{{color:#1d7a46;font-weight:700}} .warn{{color:#b0580f;font-weight:700}}
/* fit-to-page (layout fixes) */
p,li,.saral,.sujhav,.caution,.verdict,.phase,.gbox,.box,.card,.closing,.howto,.qa,.gl div,.kvt td.v,table.d td.l,table.d th{{overflow-wrap:break-word;word-break:normal;min-width:0}}
.kv>*,.charts>*,.grid3>*,.grid5>*,.glance>*,.versus>*,.toc .cols>*,.gk>*{{min-width:0}}
table.d,table.g{{max-width:100%}} table.d th{{white-space:normal;hyphens:auto}}
table.d.wide{{table-layout:auto;font-size:8.2pt;line-height:1.25}} table.d.wide th,table.d.wide td{{padding-left:0.5mm!important;padding-right:0.5mm!important;overflow-wrap:anywhere}}

.charts svg,.cv-chart svg{{max-width:100%;height:auto}}
h1.khand,h2.h,h3,h4,.kvh,.cap,.capline,.khandsub{{break-after:avoid;page-break-after:avoid}}
h2.h+*,h3+*,.kvh+*{{break-before:avoid}}
.lifebar div.nar{{font-size:0}}
.qa,.shloka-box,.cv-saujanya{{max-width:100%}} .lifeaxis span{{width:max-content;display:block}} .lifeaxis span span{{display:inline;position:static;transform:none!important;width:auto}}
"""
def esc(s): return s
def table(head,rows,cls='d',first_left=True,rowcls=None,colstyle=None):
    h='<tr>'+''.join(f'<th{" class=l" if (j==0 and first_left) else ""}>{x}</th>' for j,x in enumerate(head))+'</tr>'
    b=''
    for i,r in enumerate(rows):
        rc=f' class="{rowcls[i]}"' if rowcls and rowcls[i] else ''
        b+=f'<tr{rc}>'+''.join(f'<td{" class=l" if (j==0 and first_left) else ""}>{x}</td>' for j,x in enumerate(r))+'</tr>'
    if cls=='d' and len(head)>=10: cls='d wide'
    return f'<table class="{cls}">{h}{b}</table>'
def kv(rows,title=None,red=()):
    o=f'<div class="kvh">{title}</div>' if title else ''
    o+='<table class="kvt">'+''.join(f'<tr><td class="k">{k}</td><td class="c">:</td><td class="v{" r" if k in red else ""}">{v}</td></tr>' for k,v in rows)+'</table>'
    return o
def kbk(left,right): return f'<div class="kv"><div>{left}</div><div>{right}</div></div>'
def h2(title,n=None,center=False,id_=None):
    i=f' id="{id_}"' if id_ else ''
    return f'<h2 class="h{" c" if center else ""}"{i}>{f"<span class=n>{n}</span>" if n is not None else ""}<span>{title}</span></h2>'
def h3(t): return f'<h3 class="s">{t}</h3>'
def dateline(t): return f'<h3 class="dl">{t}</h3>'
def saral(t): return f'<div class="saral"><b class="l">सरल शब्दों में:</b>{t}</div>'
def sujhav(t): return f'<div class="sujhav"><span class="l">सुझाव:</span>{t}</div>'
def caution(t): return f'<div class="caution">{t}</div>'
def verdict(t,ok=True): return f'<div class="verdict{" ok" if ok else ""}">{t}</div>'
def khand(title,sub=None): return f'<h1 class="khand">{title}</h1>'+(f'<div class="khandsub">{sub}</div>' if sub else '')+'<div class="orn"></div>'
def legend_planets(AB_HI,PL_HI,extra=''):
    o='<div class="legend">'+''.join(f'<span><i class="ldot" style="background:{PCOL[p]}"></i>{AB_HI[p]} = {PL_HI[p]}</span>' for p in ['Sun','Moon','Mars','Mercury','Jupiter','Venus','Saturn','Rahu','Ketu'])
    return o+f'<span><b style="color:{MAROON}">ल</b> = लग्न</span>'+(f'<br>{extra}' if extra else '')+'</div>'
# ---------------- North-Indian chart ----------------
ITEMPOS={1:(150,62),2:(75,24),3:(26,75),4:(75,150),5:(26,225),6:(75,272),7:(150,236),8:(225,272),9:(274,225),10:(225,150),11:(274,75),12:(225,24)}
NUMPOS={1:(150,134),2:(75,64),3:(62,79),4:(134,154),5:(62,229),6:(75,246),7:(150,176),8:(225,246),9:(238,229),10:(166,154),11:(238,79),12:(225,64)}
def _tw(t):
    """Rough advance width of a label in em (Mukta bold): Devanagari marks count less."""
    import unicodedata as _u
    w=0.0
    for ch in str(t):
        if _u.category(ch) in ('Mn','Mc'): w+=0.12
        elif ch==' ': w+=0.26
        elif '\u0900'<=ch<='\u097f': w+=0.62
        elif ch in '()': w+=0.3
        elif ch.isupper(): w+=0.64
        else: w+=0.52
    return w
def north_chart_std(lagna_sign,items,w=300,h=300,deg=False,fs=None,numfs=None,stroke=1.0):
    """items: {house:[(label,colour,degstr_or_None)]}. Drawn on a 300x300 grid scaled to w x h (PL-style wide rectangle allowed)."""
    sx=w/300; sy=h/300; X=lambda x:x*sx; Y=lambda y:y*sy
    fs=fs or (12.5 if deg else 15); numfs=numfs or (10.5 if deg else 11.5)
    s=(f'<svg width="100%" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" style="max-width:{w}px">'
       f'<rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="4" fill="{CREAM}" stroke="{SAFF}" stroke-width="{3*stroke}"/>'
       f'<rect x="5" y="5" width="{w-10}" height="{h-10}" rx="2" fill="none" stroke="{MAROON}" stroke-width="{1.1*stroke}"/>')
    L=f'stroke="{MAROON}" stroke-width="{1.0*stroke}"'
    s+=f'<line x1="5" y1="5" x2="{w-5}" y2="{h-5}" {L}/><line x1="{w-5}" y1="5" x2="5" y2="{h-5}" {L}/>'
    s+=f'<polygon points="{w/2},5 {w-5},{h/2} {w/2},{h-5} 5,{h/2}" fill="none" {L}/>'
    halo=f'paint-order="stroke" stroke="{CREAM}" stroke-width="3" stroke-linejoin="round"'
    for hs in range(1,13):
        nx,ny=NUMPOS[hs]
        s+=f'<text x="{X(nx):.1f}" y="{Y(ny)+numfs*0.35:.1f}" font-size="{numfs}" fill="#8a6a3a" text-anchor="middle" font-family="Mukta">{(lagna_sign+hs-1)%12+1}</text>'
        it=items.get(hs,[])
        if not it: continue
        x,y=ITEMPOS[hs]
        if deg:
            n=len(it); lh=fs*1.12; f=fs if n<=3 else fs*0.92
            y0=Y(y)-(n-1)*lh/2+f*0.36
            if hs in (2,12): y0=Y(y)-(n-1)*lh*0.2+f*0.36
            if hs in (6,8): y0=Y(y)-(n-1)*lh*0.8+f*0.36
            maxw={3:52,5:52,9:52,11:52,2:96,12:96,6:96,8:96}.get(hs,124)*sx
            est=max(_tw(lab)+(_tw(dg)*0.74 if dg else 0)+0.15 for lab,_,dg in it)*f
            if est>maxw:
                f=max(f*0.62,f*maxw/est); lh=f*1.12; y0=Y(y)-(n-1)*lh/2+f*0.36
                if hs in (2,12): y0=Y(y)-(n-1)*lh*0.2+f*0.36
                if hs in (6,8): y0=Y(y)-(n-1)*lh*0.8+f*0.36
            for i,(lab,col,dg) in enumerate(it):
                t=f'<tspan font-weight="800" fill="{col}">{lab}</tspan>'+(f'<tspan font-size="{f*0.74:.1f}" fill="#4a3a2c" dx="2">{dg}</tspan>' if dg else '')
                s+=f'<text x="{X(x):.1f}" y="{y0+i*lh:.1f}" font-size="{f:.1f}" text-anchor="middle" font-family="Mukta, Noto Sans Devanagari" {halo}>{t}</text>'
        else:
            side=hs in (3,5,9,11); longlab=any(len(lab)>2 for lab,_,_ in it)
            per=(1 if longlab else 2) if side else 3
            lines=[it[i:i+per] for i in range(0,len(it),per)]
            n=len(lines); f0=fs*(0.82 if n>=4 else 0.9 if n==3 else 1.0); lh=f0*1.12; y0=Y(y)-(n-1)*lh/2+f0*0.36
            if side: x={3:32,5:32,9:268,11:268}[hs]
            if hs in (2,12) and n>1: y0=Y(13)+f0*0.36
            if hs in (6,8) and n>1: y0=Y(287)-(n-1)*lh+f0*0.36
            maxw={3:52,5:52,9:52,11:52,2:96,12:96,6:96,8:96}.get(hs,124)*sx
            est=max(_tw(' '.join(lab for lab,_,_ in ln)) for ln in lines)*f0
            if est>maxw: f0=max(f0*0.6,f0*maxw/est); lh=f0*1.12; y0=Y(y)-(n-1)*lh/2+f0*0.36
            if hs in (2,12) and n>=1: y0=max(y0,Y(9)+f0*0.95) if n==1 else Y(9)+f0*0.95
            if hs in (6,8) and n>1: y0=Y(289)-(n-1)*lh-f0*0.25
            if side:
                w_=est if est<=maxw else maxw; x=max(x,(7+w_/2)/sx) if hs in (3,5) else min(x,(w-7-w_/2)/sx)
            for li,ln in enumerate(lines):
                t=' '.join(f'<tspan fill="{col}">{lab}</tspan>' for lab,col,_ in ln)
                s+=f'<text x="{X(x):.1f}" y="{y0+li*lh:.1f}" font-size="{f0:.1f}" font-weight="800" text-anchor="middle" font-family="Mukta, Noto Sans Devanagari" {halo}>{t}</text>'
    return s+'</svg>'
# ---------------- Sudarshan wheel ----------------
def sudarshan_wheel(rings,size=440):
    """rings: [inner,middle,outer]; each = (start_sign, {house:[(label,colour)]}). House 1 at top, counter-clockwise."""
    C=size/2; R=[36,104,164,220]; R=[r*size/440 for r in R]
    s=f'<svg width="100%" viewBox="0 0 {size} {size}" xmlns="http://www.w3.org/2000/svg" style="max-width:{size}px">'
    fills=['#FFF9E6','#FDF1DC','#FBE7CC']
    for k in (3,2,1):
        s+=f'<circle cx="{C}" cy="{C}" r="{R[k]}" fill="{fills[k-1]}" stroke="{MAROON}" stroke-width="1.2"/>'
    s+=f'<circle cx="{C}" cy="{C}" r="{R[3]+3}" fill="none" stroke="{SAFF}" stroke-width="2.4"/>'
    def pt(r,ang):  # ang in degrees, 0 = top, counter-clockwise positive
        a=math.radians(90+ang); return C+r*math.cos(a), C-r*math.sin(a)
    for hh in range(12):
        a=-15+hh*30; x1,y1=pt(R[0],a); x2,y2=pt(R[3],a)
        s+=f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{MAROON}" stroke-width="0.9"/>'
    halo='paint-order="stroke" stroke="#fffaf0" stroke-width="2.4"'
    for k,(start,items) in enumerate(rings):
        r0,r1=R[k],R[k+1]
        for hh in range(1,13):
            ang=(hh-1)*30
            nx,ny=pt(r1-8*size/440,ang)
            s+=f'<text x="{nx:.1f}" y="{ny+3:.1f}" font-size="{9*size/440:.1f}" fill="#8a6a3a" text-anchor="middle" font-family="Mukta">{(start+hh-1)%12+1}</text>'
            it=items.get(hh,[])
            if not it: continue
            rm=(r0+r1)/2-3*size/440
            per=2 if k==0 else 3
            lines=[it[i:i+per] for i in range(0,len(it),per)]
            fs=(11.5 if k==0 else 12.5)*size/440
            cx,cy=pt(rm,ang)
            for li,ln in enumerate(lines):
                yy=cy-(len(lines)-1)*fs*0.55+li*fs*1.1+fs*0.35
                t=' '.join(f'<tspan fill="{col}">{lab}</tspan>' for lab,col in ln)
                s+=f'<text x="{cx:.1f}" y="{yy:.1f}" font-size="{fs:.1f}" font-weight="800" text-anchor="middle" font-family="Mukta" {halo}>{t}</text>'
    for hh in range(1,13):
        x,y=pt(R[3]+11*size/440,(hh-1)*30)
    s+=f'<circle cx="{C}" cy="{C}" r="{R[0]}" fill="#fff" stroke="{GOLD}" stroke-width="2"/><text x="{C}" y="{C+11*size/440:.1f}" font-size="{30*size/440:.1f}" text-anchor="middle" fill="{FRAME}" font-family="Martel" font-weight="800">ॐ</text>'
    return s+'</svg>'
def om_ornament(size=70):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">'
            f'<circle cx="50" cy="50" r="46" fill="#fff" stroke="{GOLD}" stroke-width="3"/><circle cx="50" cy="50" r="40" fill="none" stroke="{FRAME}" stroke-width="1.2"/>'
            + ''.join(f'<circle cx="{50+44*math.cos(math.radians(a)):.1f}" cy="{50+44*math.sin(math.radians(a)):.1f}" r="2" fill="{SAFF}"/>' for a in range(0,360,30))
            + f'<text x="50" y="66" font-size="44" text-anchor="middle" fill="{MAROON}" font-family="Martel" font-weight="800">ॐ</text></svg>')
# ---------------- timeline helpers ----------------
LBL={"past":"भूत","present":"वर्तमान · अभी","future":"भविष्य"}; COL={"past":PAST,"present":PRES,"future":FUT}
def st(s): return f'<span class="st {s}">{LBL[s]}</span>'
def lifebar(segs,a0,a1,now,ticks,names):
    tot=a1-a0; o='<div class="lifebar">'
    for k,a,b,s in segs:
        a=max(a,a0); b=min(b,a1); w=(b-a)/tot*100
        nar_cls = ' class="nar"' if w < 4 else ''; t_attr = re.sub(r'<[^>]+>', ' ', names[k]).strip().replace('"', ''); yr_lbl = f"{int(a)}–{int(b)}" if w > 9 else ""; o += f'<div{nar_cls} title="{t_attr}" style="width:{w:.2f}%;background:{COL[s]}">{names[k]}<br>{yr_lbl}</div>'
    o+='</div><div class="lifeaxis">'+''.join(f'<span style="left:{min(100,max(0,(y-a0)/tot*100)):.2f}%{";transform:none" if y-a0<1.5 else (";transform:translateX(-100%)" if a1-y<1.5 else "")}">{y}</span>' for y in ticks)
    _p=min(100,max(0,(now-a0)/tot*100)); _tx="0" if _p<6 else ("-100%" if _p>94 else "-50%")
    o+=f'<span style="left:{_p:.2f}%;transform:translateX({_tx});top:-20mm;color:{MAROON};font-weight:800">▼ अभी</span></div>'
    o+=f'<div class="legend"><span><i class="ldot" style="background:{PAST}"></i>भूत</span><span><i class="ldot" style="background:{PRES}"></i>वर्तमान · अभी</span><span><i class="ldot" style="background:{FUT}"></i>भविष्य</span></div>'
    return '<div class="lifewrap">'+o+'</div>'
def vt(items):
    """items: [(status, when, text)]"""
    return '<div class="vt">'+''.join(f'<div class="it" style="--c:{COL[s]}"><div class="card"><span class="when">{w}</span>{st(s)}<br>{t}</div></div>' for s,w,t in items)+'</div>'
# ---------------- PDF ----------------
def browser_path():
    import shutil
    return next((path for name in ("google-chrome", "chromium", "chromium-browser")
                 if (path := shutil.which(name))), None)

def print_pdf(html_path,pdf_path):
    binary = browser_path()
    if not binary:
        raise FileNotFoundError("Chrome or Chromium is required for PDF export")
    # A separate profile avoids reusing a running desktop browser or its history.
    import tempfile
    with tempfile.TemporaryDirectory() as work:
        output = Path(work) / "report.pdf"
        subprocess.run([binary, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={work}/profile", "--generate-pdf-document-outline",
                        "--virtual-time-budget=20000", "--run-all-compositor-stages-before-draw",
                        f"--print-to-pdf={output}", Path(html_path).resolve().as_uri()],
                       capture_output=True, timeout=120, check=True)
        with output.open("rb") as doc:
            if doc.read(5) != b"%PDF-":
                raise OSError("Chrome did not return a PDF")
        import shutil
        shutil.copyfile(output, pdf_path)

def page_texts(pdf_path):
    out=subprocess.run(["pdftotext","-layout",str(pdf_path),"-"],capture_output=True,text=True).stdout
    return out.split('\f')[:-1] if out.endswith('\f') else out.split('\f')
def locate_pages(pdf_path,keys_titles,start=2):
    T=[re.sub(r'\s+','',t) for t in page_texts(pdf_path)]; pages={}; last=start
    for key,title in keys_titles:
        k0=re.sub(r'\s+','',re.sub('<[^>]+>','',title))[:16]
        for k in range(last,len(T)):
            if k0 in T[k]: pages[key]=k+1; last=k; break
    return pages,len(T)
