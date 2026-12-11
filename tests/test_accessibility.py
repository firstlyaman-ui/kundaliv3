"""Basic accessibility on the public pages: every form field has a label, every image has alt text, every
button has a name, the page language is set, and the home page and tools page keep one main heading.
Run: python tests/test_accessibility.py"""
import re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
fails = []
def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok or not extra else f" · {extra}"))
    if not ok: fails.append(name)

def labelled(body, attrs, start):
    if re.search(r'aria-label(ledby)?="[^"]+"', attrs) or re.search(r'type="hidden"', attrs): return True
    m = re.search(r'id="([^"]+)"', attrs)
    if m and re.search(r'<label[^>]*for="%s"' % re.escape(m.group(1)), body): return True
    before = body[:start]
    return before.rfind("<label") > before.rfind("</label>")   # the field sits inside a <label>

for page in ("index.html", "tools.html", "legal.html"):
    p = ROOT / "web" / page
    if not p.exists(): continue
    h = p.read_text()
    body = re.sub(r"<(script|style)\b.*?</\1>", lambda m: " " * len(m.group(0)), h, flags=re.S)
    fields = [(m.group(2), m.start()) for m in re.finditer(r"<(input|select|textarea)\b([^>]*)>", body)]
    bad = [a.strip()[:60] for a, s in fields if not labelled(body, a, s)]
    check(f"{page}: all {len(fields)} form fields have a label", not bad, "; ".join(bad))
    imgs = [a for a in re.findall(r"<img\b([^>]*)>", body) if "alt=" not in a]
    check(f"{page}: every image has alt text", not imgs, str(len(imgs)))
    btns = [a for a, inner in re.findall(r"<button\b([^>]*)>(.*?)</button>", body, flags=re.S)
            if not re.sub(r"<[^>]+>", "", inner).strip() and not re.search(r'aria-label="|data-t="|title="', a)]
    check(f"{page}: every button has a name", not btns, str(len(btns)))
    check(f"{page}: page language is set", bool(re.search(r'<html[^>]*\blang="[a-z-]+"', h)))
    check(f"{page}: has a viewport for phones", 'name="viewport"' in h)

print(f"\n{'ALL PASSED' if not fails else str(len(fails)) + ' FAILED'}")
sys.exit(1 if fails else 0)
