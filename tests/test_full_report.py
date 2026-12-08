"""Checks for the full detail report format (kundali/detail/report_full.py), on the three fictional sample charts.
  1. The 14 numbered sections appear in order, followed by 'Checks performed' and 'Limitations'.
  2. Every chart is drawn in both North and South Indian style; D10/D7/D4/D12/D60 only when the birth time is marked reliable.
  3. Every interpretive rule id used passes the two-work gate; no rule marked 'omit' is used.
  4. No book/author/source references, no selling/shop/price wording, gemstones only as gated optional tradition, no death prediction, no 'contact an astrologer' line.
  5. Disclaimers (entertainment only, no legal obligation, own risk) in English and Hindi; brand 'kundali.lifebook'; no astrologer title.
  6. Ashtakavarga: two separate calculations agree; SAV total 337.
  7. Section 10 opens with 'Current status of life' (10.1) and 'Family and relationships' (10.2), with gender-aware spouse wording; relative rules pass the gate.
  8. The free preview still finds its three blocks; the time-reliability flag does not change the chart fingerprint.
Run: /workspace/kundali-venv/bin/python tests/test_full_report.py"""
import os, sys, re, json, datetime as dt, tempfile, secrets
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
os.environ.setdefault("UNLOCK_TOKEN_SECRET", secrets.token_hex(16)); os.environ.setdefault("KV3_LOCAL_STORE", tempfile.mkdtemp(prefix="kdf_"))
from kundali.detail.report_full import build_full
from kundali.detail.report_detail import KB, ok2, DISC_EN, DISC_HI
from kundali.detail.refguard import find_refs
from kundali.report import compute, norm_input
FX = json.load(open(os.path.join(ROOT, "tests", "fixtures", "plain_independent.json")))
NOW = dt.datetime(2026, 11, 24, 12, 0)
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  [{extra}]" if (extra and not cond) else ""))
    if not cond: fails.append(name)
def plain(h):
    h = re.sub(r'<style.*?</style>|<svg.*?</svg>', ' ', h, flags=re.S); return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h))
ORDER = ['janma', 'panchang', 'planets', 'charts', 'bhava', 'strength', 'yoga', 'dasha', 'transit', 'areas', 'timing', 'remedies', 'glossary', 'method']
for name, ch in FX["charts"].items():
    for sure in (False, True):
        inp = norm_input(dict(ch["input"])); inp['time_sure'] = sure
        comp = compute(inp, NOW)
        for L in (('en', 'hi', 'bi') if not sure else ('en',)):
            tag = f"{name} {L} sure={sure}"
            html, R = build_full(inp, L, NOW, comp)
            ids = re.findall(r'<h2 class="h" id="([a-z]+)"', html)
            secs = [i for i in ids if i in ORDER]
            check(f"{tag}: 14 sections in order", secs == ORDER, str(secs))
            check(f"{tag}: section numbers 1..14", re.findall(r'<h2 class="h" id="[a-z]+"><span class="n">(\d+)</span>', html) == [str(i) for i in range(1, 15)])
            check(f"{tag}: checks + limitations present", 'id="checks"' in html and 'id="limits"' in html and html.index('id="checks"') < html.index('id="limits"'))
            n_n, n_s = html.count('North Indian') if L != 'hi' else html.count('उत्तर भारतीय'), html.count('South Indian') if L != 'hi' else html.count('दक्षिण भारतीय')
            want = 8 if sure else 3
            check(f"{tag}: {want} charts in both styles", html.count('<svg') >= 2 * want + 1 and n_n == n_s, f"svg={html.count('<svg')} N={n_n} S={n_s}")
            # the D10 chart (heading + drawn chart) only with a confirmed time; the planet-only varga readings table may name D10 either way
            check(f"{tag}: D10+ charts only when time is reliable", ('Dashamsa (D10)' in html or bool(re.search(r'D10 · [^<]*(North Indian|उत्तर भारतीय)', html))) == sure or L == 'hi')
            check(f"{tag}: divisional readings present", ('What each divisional chart says' in html or 'हर वर्ग चार्ट क्या कहता है' in html) and ('D60 ·' in html) == sure)
            bad = [i for i in R.used if not ok2(i) or KB.get(i, {}).get('use') == 'omit']
            check(f"{tag}: all {len(R.used)} rule ids pass the two-work gate", not bad, str(bad[:5]))
            from kundali.detail.deep5 import KBD
            check(f"{tag}: asterisk entries are marked asterisk and never counted as gated use", all(KBD[i]['status'] == 'asterisk' for i in R.ast) and not set(R.ast) & set(R.used), str(R.ast[:5]))
            check(f"{tag}: no omitted kb_deep entry printed", not [i for i in set(R.used) | set(R.ast) if KBD.get(i, {}).get('status') == 'omit'])
            if L != 'hi': check(f"{tag}: asterisk legend near start and in Limitations", html.count('drawn from a single traditional source') >= 2 and html.index('drawn from a single traditional source') < html.index('id="janma"'))
            if L == 'en': check(f"{tag}: deep sections present (planet signs, wealth, body map)", all(x in html for x in ('id="planet-signs"', 'id="wealth-src"', 'id="body-map"')))
            if L == 'en' and R.ast: check(f"{tag}: asterisk entries print with a trailing *", ' *' in plain(html))
            t = plain(html)
            check(f"{tag}: no source references", not find_refs(t), str(find_refs(t)[:5]))
            check(f"{tag}: final text scan clean", not R.scan_hits, str(R.scan_hits))
            check(f"{tag}: gemstones subsection inside remedies, after the free practices", 'id="gems"' in html and html.index('id="remedies"') < html.index('Regular prayer' if L != 'hi' else 'नियमित प्रार्थना') < html.index('id="gems"') < html.index('id="glossary"'))
            gsec = plain(html[html.index('id="gems"'):html.index('id="glossary"')])
            check(f"{tag}: gemstones: no selling, shop, price or link", not re.search(r'₹|\bRs\.?\s?\d|https?:|www\.|\bcarat|\bratti|discount|\bbuy\b|order now|\bcall\b|whatsapp|ख़रीदें|दाम', gsec, re.I))
            check(f"{tag}: gemstones: belief + no-guarantee line", ('traditional belief' in gsec and 'No stone guarantees' in gsec) if L == 'en' else ('पारंपरिक मान्यता' in gsec))
            gids = [i for i in R.used if i.startswith('GEM-')]
            check(f"{tag}: gemstone rules all pass the gate", gids and all(ok2(i) for i in gids), str(gids))
            if L == 'en':
                check(f"{tag}: gemstones: avoid list and node caution present", 'Stones to avoid' in gsec and 'Rahu and Ketu rule no house' in gsec)
            check(f"{tag}: no 'contact an astrologer' CTA", not re.search(r'contact (?:an|our) astrologer', t, re.I))
            check(f"{tag}: disclaimers EN+HI", DISC_EN in html and DISC_HI in html and 'use it at your own risk' in html and 'अपने जोखिम' in html)
            check(f"{tag}: brand without astrologer title", 'kundali.lifebook' in html and not re.search(r'(astrologer|ज्योतिषी|ज्योतिषाचार्य|pandit|पंडित)\W{0,3}Shubham', html, re.I))
            check(f"{tag}: ashtakavarga cross-check", R.av['ok'] and sum(R.av['sav']) == 337)
            check(f"{tag}: no template leaks", not re.search(r'\{[a-z_]+\}|None\b|\bnan\b', t))
            check(f"{tag}: 10.1 current status + 10.2 family present, before the other life areas", 'id="now"' in html and 'id="family"' in html and html.index('id="areas"') < html.index('id="now"') < html.index('id="family"') < html.index('id="la-personality"'))
            check(f"{tag}: TOC lists 10.1 and 10.2", R.toc.index('areas') < R.toc.index('now') < R.toc.index('family') < R.toc.index('timing'))
            if L == 'en':
                fam = html[html.index('id="family"'):html.index('id="la-personality"')]
                if inp['gender'] == 'M': check(f"{tag}: male chart says Wife, not Husband", '>Wife<' in fam and 'Husband' not in fam)
                else: check(f"{tag}: female chart says Husband, not Wife", '>Husband<' in fam and '>Wife<' not in fam)
                check(f"{tag}: no fate/death wording in family section", not re.search(r'\b(die|dies|death|destroy|destruction|loss of (father|mother|wife|husband))\b', plain(fam).replace('lifespan or life events', ''), re.I))
            check(f"{tag}: relative rules pass the gate", all(ok2(i) for i in ('REL-HOUSES', 'REL-KARAKA', 'REL-JUDGE')) and 'REL-JUDGE' in R.used)
            if L == 'en' and not sure:
                import app
                pv = app._preview(html, L, 'v6')
                check(f"{tag}: preview keeps cover, glance, section 1", '<div class="cover">' in pv and 'id="glance"' in pv and 'id="janma"' in pv and 'id="bhava"' not in pv)
# partner: the couple appendix is added after section 14
inp = dict(FX["charts"]["Sample_Devi"]["input"]); inp["partner"] = dict(FX["charts"]["Rohit_Agarwal"]["input"])
html, R = build_full(inp, 'en', NOW)
check("partner: couple appendix after section 14", 'couplewrap' in html and html.index('id="method"') < html.index('id="couple"'))
check("partner: no source references / scan clean", not find_refs(plain(html)) and not R.scan_hits)
import app, pay
base = dict(name="Test Person", date="1985-01-01", time="06:00", lat=28.6, lon=77.2, tz=5.5)
check("time_sure is not part of the chart fingerprint", pay.bind_hash(app.ReportReq(**base)) == pay.bind_hash(app.ReportReq(**base, time_sure=True)))
# ---- gemstone logic unit tests (synthetic lordship maps; no real person's data)
from kundali.detail import gems5
import kundali.detail.report_full as RF
ARIES = ['Mars','Venus','Mercury','Moon','Sun','Mercury','Venus','Mars','Jupiter','Saturn','Saturn','Jupiter']
g = gems5.plan(lambda h: ARIES[h-1], lambda p: 'neutral', lambda p: False)
check("gems5: Aries -> Lagna lord and 5th lord pass", [x[0] for x in g['rec']] == ['Sun', 'Mars'], str(g['rec']))
check("gems5: Aries -> 3rd/6th lord Mercury avoided, 9th+12th lord Jupiter only 'views'", ('Mercury', 'dusthana', [3, 6]) in g['avoid'] and ('Jupiter', 'mixed', [9, 12]) in g['views'])
g = gems5.plan(lambda h: ARIES[h-1], lambda p: 'debilitated' if p == 'Sun' else 'neutral', lambda p: p == 'Mars')
check("gems5: debilitated/combust candidates move to 'views'; nothing recommended", not g['rec'] and {x[0] for x in g['views']} >= {'Sun', 'Mars'})
FAKE = {1: 'Saturn', 5: 'Jupiter', 9: 'Venus'}
g = gems5.plan(lambda h: FAKE.get(h, 'Moon'), lambda p: 'neutral', lambda p: False)
check("gems5: enemy pair barred by both traditions is flagged", ('Jupiter', 'Venus') in g['clash'], str(g['clash']))
inp = norm_input(dict(FX["charts"]["Sample_Devi"]["input"])); comp = compute(inp, NOW)
_plan, _ok2 = RF.gem_plan, RF.ok2
try:
    RF.gem_plan = lambda *a: dict(rec=[], views=[], avoid=[], none=[], clash=[])
    h0, _ = build_full(inp, 'en', NOW, comp)
    check("gems: no stone recommended when no rule passes", 'No planet in this chart passes all the checked rules' in h0 and 'Stones that pass the rules' not in h0)
    RF.gem_plan = _plan
    RF.ok2 = lambda i: False if i == 'GEM-TRIKONA' else _ok2(i)
    h1, _ = build_full(inp, 'en', NOW, comp)
    check("gems: gate failure -> nothing suggested", 'did not pass the two-work check' in h1 and 'Stones that pass the rules' not in h1)
finally:
    RF.gem_plan, RF.ok2 = _plan, _ok2
print(f"\n{len(fails)} failing" if fails else "\nALL PASS"); sys.exit(1 if fails else 0)
