"""Retired-version cleanup, V6 wording fixes, city names, install support, backtest harness. Run: python tests/test_cleanup_and_polish.py"""
import os, sys, re, html, tempfile, secrets, datetime as dt, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "vendor"))
os.environ["KV3_LOCAL_STORE"] = tempfile.mkdtemp(prefix="kv3cp_"); os.environ["UNLOCK_TOKEN_SECRET"] = secrets.token_hex(16); os.environ["ADMIN_PASSWORD"] = secrets.token_hex(8)
import app
from fastapi.testclient import TestClient
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}"))
    if not cond: fails.append(name)
def text(h):
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", h, flags=re.S); h = re.sub(r"<svg.*?</svg>", "", h, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", " ", h))
c = TestClient(app.app)
# retired pages -> V6
for p in ("/v9", "/v10x", "/v9.5"):
    r = c.get(p, follow_redirects=False); check(f"{p} (an old product page) redirects permanently to /v6", r.status_code == 301 and r.headers.get("location") == "/v6")
check("/v6 and /v7 pages load", c.get("/v6").status_code == 200 and c.get("/v7").status_code == 200)
check("BUILD retains historical report engines", set(app.BUILD) == {"v6", "v7", "v8"})
check("/v8 and /diary pages load", c.get("/v8").status_code == 200 and c.get("/diary").status_code == 200)
for src in ("build_plain", "build_detail", "build_classic", "build_book", "build_part_plain"):
    check(f"app.py no longer imports {src}", src not in open(os.path.join(ROOT, "app.py"), encoding="utf-8").read().split("BUILD =")[0])
check("web/parts (stale index fragments) is gone", not os.path.exists(os.path.join(ROOT, "web", "parts")))
body = dict(name="T", gender="M", date="1990-05-17", time="10:30", place="Lucknow", lat=26.85, lon=80.95, tz=5.5, lang="en")
for v in ("v6", "v7", "v9", "legacy", "x"):
    r = c.post("/api/report", json=dict(body, ver=v)); check(f"report request for name {v!r} works", r.status_code == 200 and ("no longer available" in r.text if v=="v7" else "kv3lock" in r.text))
# install support
m = c.get("/manifest.webmanifest"); check("manifest is served", m.status_code == 200 and m.json()["short_name"] == "kundali.lifebook" and len(m.json()["icons"]) == 3)
for n in ("icon-192.png", "icon-512.png", "icon-maskable-512.png", "apple-touch-icon.png"):
    r = c.get("/icons/" + n); check(f"/icons/{n} is a PNG", r.status_code == 200 and r.content[:4] == b"\x89PNG")
check("unknown icon is a 404", c.get("/icons/../app.py").status_code in (404, 422) and c.get("/icons/x.png").status_code == 404)
check("home page links the manifest", 'rel="manifest"' in c.get("/").text)
# city names
from kundali.translit import name_hi
check("Lucknow is written correctly in Hindi", name_hi("Lucknow") == "लखनऊ")
check("city with state keeps the comma", name_hi("Bahraich, Uttar Pradesh") == "बहराइच, उत्तर प्रदेश")
# V6 wording
from kundali.combined.merge import build_html_v6_all
NOW = dt.datetime(2026, 11, 29, 12, 0)
inp = dict(Y=1990, M=5, D=17, h=10, mi=30, s=0, tz=5.5, lat=26.85, lon=80.95, place_en="Lucknow", gender="M", name_en="Asha Verma", name_hi="आशा वर्मा", events=[], life={}, feedback=[])
comp = app.compute(inp, NOW)
en = text(build_html_v6_all(inp, "en", NOW, comp)[0]); hi = text(build_html_v6_all(inp, "hi", NOW, comp)[0])
check("no 'an less' in the English V6", not re.search(r"\ban (less|very|friendly|weak)\b", en))
check("Hindi V6 cover shows लखनऊ, not a rule-based spelling", "लखनऊ" in hi and "लुक्क्नोव" not in hi)
check("Hindi V6 'Unverified' lines are in Hindi", "Unverified:" not in hi and "dig-bala" not in hi and "cross-check" not in hi, str(re.findall(r"[^\n]{0,40}cross-check[^\n]{0,30}", hi)[:1]))
check("Hindi V6: table notes and yoga names are Hindi", not any(x in hi for x in ("not confirmed in two works", "Gem rule", "Gaja Kesari yoga", "palm never used", "Classical dana items")))
# V7 outputs
from kundali.v7.report_v7 import build_html_v7
h7 = text(build_html_v7(dict(inp, events=[dict(kind="job", year=2014, certainty="sure")]), "hi", NOW, comp)[0])
check("V7 Hindi: turning-point months are Hindi", not re.search(r"\b(Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d{4}", h7), str(re.findall(r"\b[A-Z][a-z]{2} \d{4}", h7)[:3]))
# backtest harness runs
r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "backtest.py"), os.path.join(ROOT, "tests", "fixtures", "backtest_example_SYNTHETIC.csv")], capture_output=True, text=True, timeout=250)
h7p = text(build_html_v7(dict(inp), "hi", NOW, comp)[0])
check("V7 Hindi shows the Hindi place name", "लखनऊ" in h7p)
check("backtest harness runs on the synthetic example", r.returncode == 0 and "| marriage |" in r.stdout and "| job |" in r.stdout, r.stderr[-200:])
try: os.remove(os.path.join(ROOT, "tests", "fixtures", "backtest_report.md"))
except OSError: pass
print("\n" + ("ALL PASSED" if not fails else "FAILED: " + ", ".join(fails))); sys.exit(1 if fails else 0)
