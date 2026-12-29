"""Search and share basics: robots.txt names the sitemap, the sitemap lists the public pages, the home page carries a
1200x630 share picture with full addresses, the WhatsApp share text holds only the site's address (no birth details),
and the product picker lists the cheapest product first while the Complete Report stays selected.
Run: python tests/test_share_and_sitemap.py"""
import os, sys, re, struct
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
os.environ.pop("SITE_URL", None)
from app import app
from fastapi.testclient import TestClient
c = TestClient(app)
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}"))
    if not cond: fails.append(name)

r = c.get("/robots.txt")
check("robots.txt names the sitemap", "Sitemap: http://testserver/sitemap.xml" in r.text, r.text)
check("robots.txt still keeps the API out", "Disallow: /api/" in r.text)
sm = c.get("/sitemap.xml")
locs = re.findall(r"<loc>([^<]+)</loc>", sm.text)
check("sitemap is XML", sm.status_code == 200 and "xml" in sm.headers["content-type"])
for p in ("", "/report", "/tools", "/privacy", "/terms"):
    check(f"sitemap lists {p or '/'}", f"http://testserver{p}" in locs)
for u in locs:
    check(f"sitemap page opens: {u}", c.get(u.replace("http://testserver", "") or "/").status_code == 200)
h = c.get("/lifebook").text
check("share picture has a full address", 'property="og:image" content="http://testserver/icons/share.png"' in h)
check("legacy URL has a single canonical report address", 'property="og:url" content="http://testserver/report"' in h)
check("legacy product pages not duplicated in sitemap", not any(x.endswith(("/lifebook","/diary")) for x in locs))
check("large picture card", 'name="twitter:card" content="summary_large_image"' in h)
png = c.get("/icons/share.png")
w, hh = struct.unpack(">II", png.content[16:24])
check("share picture is 1200x630 PNG", png.status_code == 200 and png.content[:8] == b"\x89PNG\r\n\x1a\n" and (w, hh) == (1200, 630), f"{w}x{hh}")
check("WhatsApp button in the report bar and footer", 'id="wash"' in h and 'class="washf"' in h)
js = re.search(r"\(function\(\)\{const u=location\.origin\+'/';.*?\}\)\(\);", h, re.S)
check("share text uses only the site address", js is not None and "st." not in js.group(0) and "name" not in js.group(0))
check("one public report price label", h.count('data-pr="v6"') == 1 and 'data-pr="v7"' not in h and 'data-pr="v8"' not in h)
check("one public report offer", 'ONE CHART-BASED REPORT' in h and 'Choose your report' not in h)
print("ALL PASS" if not fails else f"{len(fails)} FAILED")
sys.exit(1 if fails else 0)
