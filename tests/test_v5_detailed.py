"""Detailed checks for the earlier V5 layout (report_v5.build_html_v5: V4 layout + 2-source gate + couple section).
  The live V5 report now uses report_v5full (see tests/test_v5_full.py); this builder is still used for the couple appendix.
  1. Rule conditions: on the three sample charts, the placement rules that fire must equal the rules expected from an
     independent second calculation (tests/fixtures/v4_independent.json), and no rule marked 'omit' is ever used.
  2. Yoga conditions recomputed independently from the second calculation's signs.
  3. Periods: the current main/sub period equals the independent calculation; the 'next 5 years' windows print the
     engine's exact dates; no amounts, banned words or source references in that section.
  4. Trace: every printed paragraph/list item/box of the EN report is recorded in the internal trace with a source.
  5. Page caps for the earlier layout ('v5classic'; the new full V5 format has no page cap): HI and EN under 20 pages (max 19), bilingual under 40 (max 39), rendered with the local PDF printer.
Run: /workspace/kundali-venv/bin/python tests/test_v5_detailed.py      (V4_SKIP_PDF=1 skips the slow page-cap render)"""
import os, sys, re, json, datetime as dt, tempfile, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
os.environ.setdefault("UNLOCK_TOKEN_SECRET", "t" * 32)
from kundali.v5.report_v5 import build_html_v5, KB, banned_in, ok2
from kundali.v5.plain_planets import P as PTXT
from kundali.v5.plain_lords import P as LTXT
from kundali.v5.plain_misc import NAK as NTXT
from kundali.v5.refguard import find_refs
from kundali.report import compute, norm_input

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}")); cond or fails.append(name)

FX = json.load(open(os.path.join(ROOT, "tests", "fixtures", "v4_independent.json")))
NOW = dt.datetime(*FX["now"])
SIGNS = ['ARIES','TAURUS','GEMINI','CANCER','LEO','VIRGO','LIBRA','SCORPIO','SAGITTARIUS','CAPRICORN','AQUARIUS','PISCES']
RULER = ['Mars','Venus','Mercury','Moon','Sun','Mercury','Venus','Mars','Jupiter','Saturn','Saturn','Jupiter']   # sign rulers
OWN = {'Sun': {4}, 'Moon': {3}, 'Mars': {0, 7}, 'Mercury': {2, 5}, 'Jupiter': {8, 11}, 'Venus': {1, 6}, 'Saturn': {9, 10}}
EXA = {'Sun': 0, 'Moon': 1, 'Mars': 9, 'Mercury': 5, 'Jupiter': 3, 'Venus': 11, 'Saturn': 6}
PL = ['Sun','Moon','Mars','Mercury','Jupiter','Venus','Saturn','Rahu','Ketu']
ok_id = lambda i: i in KB and KB[i]['use'] != 'omit' and ok2(i)   # ok2: 2-source gate (kb_gate.json)

for name, ch in FX["charts"].items():
    lon = ch["independent_longitudes"]
    sg = {p: int(lon[p] // 30) for p in PL}; lag = int(lon['Asc'] // 30)
    hh = {p: (sg[p] - lag) % 12 + 1 for p in PL}
    nak = int(lon['Moon'] // (360 / 27))
    inp = norm_input(ch["input"]); comp = compute(inp, NOW)
    html, R = build_html_v5(inp, 'en', NOW, comp)
    used = set(R.used); F = comp[3]
    # 1) placement / lordship / star / rising-sign rules
    exp = set()
    for p in PL:
        i = f'PLANET-{p.upper()}-IN-{hh[p]:02d}'
        if ok_id(i) and i in PTXT: exp.add(i)
    for h in range(1, 13):
        lo = RULER[(lag + h - 1) % 12]; i = f'LORD-{h:02d}-IN-{hh[lo]:02d}'
        if ok_id(i) and i in LTXT: exp.add(i)
    i = f'NAK-{nak + 1:02d}'
    if ok_id(i) and i in NTXT: exp.add(i)
    if ok_id('FUNC-' + SIGNS[lag]): exp.add('FUNC-' + SIGNS[lag])
    fam = {i for i in used if i.startswith(('PLANET-', 'LORD-', 'NAK-', 'FUNC-'))}
    check(f"{name}: placement rules expected from the independent chart all fire ({len(exp)})", exp <= used, str(sorted(exp - used)))
    gated = sorted(i for i in used if not ok2(i))
    check(f"{name}: no point below the 2-source gate is printed", not gated, str(gated))
    check(f"{name}: no placement rule fires without its condition", fam <= exp, str(sorted(fam - exp)))
    check(f"{name}: no 'omit' rule used", not [i for i in used if KB.get(i, {}).get('use') == 'omit'], str([i for i in used if KB.get(i, {}).get('use') == 'omit']))
    import re as _re
    check(f"{name}: top 'About you' block has nature, body build and abilities", all(x in html for x in ('id="aboutyou"', 'Nature', 'Body build', 'Abilities, strengths and weaknesses')))
    check(f"{name}: planets/parts condensed into key points (no planet-by-planet or part-by-part cards)", 'keypts' in html and 'The planets one by one' not in html and 'The twelve parts of the chart' not in html)
    # 2) yogas (conditions recomputed from independent signs)
    KEN = (1, 4, 7, 10)
    for y, p in (('YOGA-RUCHAKA','Mars'),('YOGA-BHADRA','Mercury'),('YOGA-HAMSA','Jupiter'),('YOGA-MALAVYA','Venus'),('YOGA-SASA','Saturn')):
        want = (sg[p] in OWN[p] or sg[p] == EXA[p]) and hh[p] in KEN and ok_id(y)
        check(f"{name}: {y} {'forms' if want else 'absent'}", (y in used) == want)
    frm = lambda a, b: (sg[b] - sg[a]) % 12 + 1
    if frm('Moon', 'Jupiter') in KEN and ok_id('YOGA-GAJAKESARI'): check(f"{name}: YOGA-GAJAKESARI forms (Jupiter in a strong place from the Moon)", 'YOGA-GAJAKESARI' in used)
    ex = ('Sun', 'Rahu', 'Ketu', 'Moon')
    m2 = [q for q in PL if q not in ex and frm('Moon', q) == 2]; m12 = [q for q in PL if q not in ex and frm('Moon', q) == 12]
    want = 'YOGA-DURUDHARA' if m2 and m12 else 'YOGA-SUNAPHA' if m2 else 'YOGA-ANAPHA' if m12 else None
    want = want if want and ok_id(want) else None
    got = [i for i in ('YOGA-DURUDHARA', 'YOGA-SUNAPHA', 'YOGA-ANAPHA') if i in used]
    check(f"{name}: Moon-flank yoga = {want}", got == ([want] if want else []), str(got))
    sak = frm('Jupiter', 'Moon') in (6, 8, 12) and hh['Moon'] not in KEN and ok_id('YOGA-SAKATA')
    check(f"{name}: YOGA-SAKATA {'forms' if sak else 'absent'}", ('YOGA-SAKATA' in used) == sak)
    # 3) periods
    md, ad = F.cur_md[0], F.cur_ad[1]
    check(f"{name}: current period {md}/{ad} equals independent {ch['independent_current']}", [f'{md}/{ad}'] == ch['independent_current'])
    five = html.split('Current and next 5 years', 1)[1].split('Conclusion', 1)[0] if 'Current and next 5 years' in html else ''
    check(f"{name}: next-5-years section present", bool(five))
    end5 = NOW + dt.timedelta(days=int(365.25 * 5))
    d_ = lambda d: f'{d.day:02d}-{d.month:02d}-{d.year}'
    wins = sorted(F.ads_between(NOW, end5), key=lambda k: F.T[k][0])
    miss = [k for k in wins if d_(max(F.T[k][0], NOW)) not in five or d_(F.T[k][1]) not in five]
    check(f"{name}: all {len(wins)} sub-period windows printed with engine dates", wins and not miss, str(miss))
    far = []
    for k in wins:
        ik = f'{k[0]}/{k[1]}'
        if ik in ch['independent_sub_periods']:
            e = F.T[k][1].date(); i = dt.date.fromisoformat(ch['independent_sub_periods'][ik][1])
            if abs((e - i).days) > 3: far.append((ik, str(e), str(i)))
    check(f"{name}: window end dates agree with the independent calculation (<=3 days)", not far, str(far))
    for nm, t_, a_, b_ in F.ingress_list(NOW, end5, names=('Saturn', 'Jupiter', 'Rahu')):
        if nm == 'Ketu': continue
        if d_(t_) not in five: check(f"{name}: ingress {nm} {d_(t_)} printed", False)
    txt5 = re.sub(r'<[^>]+>', ' ', five)
    amt = re.findall(r'₹|\bRs\.?\s|\brupees?\b|\blakh|\bcrore|लाख|करोड़|रुपये|\d+\s*%', txt5, re.I)
    check(f"{name}: no amounts in next-5-years", not amt, str(amt))
    check(f"{name}: no banned words / references in next-5-years", not banned_in(five) and not find_refs(txt5), str(banned_in(five)))
    check(f"{name}: no guarantee wording in next-5-years", not re.search(r'\b(will definitely|guaranteed to|certainly will|sure to)\b', txt5, re.I))
    # 4) trace covers every printed block
    tr = R.trace; tt = ' ¶ '.join(x['text'] for x in tr)
    check(f"{name}: trace items carry a source", tr and all(x['source'] for x in tr))
    from kundali.v5.report_v5 import GATE as _G
    badt = sorted({i for x in tr for i in x['kb'] if not (ok_id(i) or (i not in KB and i in _G and ok2(i)))})
    check(f"{name}: trace ids are real (KB or 2-source gate), pass the gate and are not 'omit'", not badt, str(badt))
    body = html.split('<body>', 1)[1]
    body = re.sub(r'<div class="disc">.*?</div>|<p class="kv3note">.*?</p>', ' ', body, flags=re.S)
    blocks = re.findall(r'<p class="formal[^"]*">(.*?)</p>|<li>(.*?)</li>|<div class="(?:saral|sujhav|caution|mat|verdict[^"]*)">(.*?)</div>', body, flags=re.S)
    norm = lambda x: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', x)).strip()
    untraced = []
    for b in blocks:
        x = norm(''.join(b)); x = re.sub(r'^(In simple words:|Suggestion:|सरल शब्दों में:|सुझाव:)\s*', '', x)
        x = re.sub(r'^(Temperament|Body and bearing|Effect of the rising sign|Effect of the Moon sign|Birth star|Weather \(slow planets’ movement\)):\s*', '', x)
        if len(x) < 12: continue
        if x[:80] not in re.sub(r'\s+', ' ', tt): untraced.append(x[:90])
    check(f"{name}: every printed block is in the trace ({len(blocks)} blocks)", not untraced, str(untraced[:5]))

# 5) page caps
if os.environ.get('V4_SKIP_PDF') != '1':
    import app
    from kundali.pdf_local import build_pdf
    d = tempfile.mkdtemp()
    for name, ch in FX["charts"].items():
        for L, cap in (('hi', 19), ('en', 19), ('bi', 39)):
            f = os.path.join(d, f'{name}_{L}.pdf')
            build_pdf(ch["input"], L, NOW, None, f, ver='v5classic', head_extra=app.WATERMARK)
            n = int(subprocess.run(['pdfinfo', f], capture_output=True, text=True).stdout.split('Pages:')[1].split()[0])
            check(f"{name} {L.upper()}: {n} pages <= {cap}", n <= cap)
else:
    print("SKIP page caps (V4_SKIP_PDF=1)")

print(f"\n{len(fails)} failing" if fails else "\nALL PASS"); sys.exit(1 if fails else 0)
