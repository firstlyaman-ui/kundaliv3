"""detail must not change classic or plain output. Golden SHA-256 of classic and plain report HTML for the fixture charts, recorded from
master before detail (tests/fixtures/classic_plain_golden.json). Regenerate only on purpose: python tests/test_classic_plain_regression.py --record
Run: /workspace/kundali-venv/bin/python tests/test_classic_plain_regression.py"""
import os, sys, json, gzip, re, html, difflib, hashlib, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
os.environ.setdefault("UNLOCK_TOKEN_SECRET", "t" * 32)
from kundali.report import build_html
from kundali.report import compute
FX = json.load(open(os.path.join(ROOT, "tests", "fixtures", "plain_independent.json")))
NOW = dt.datetime(*FX["now"])
GOLD = os.path.join(ROOT, "tests", "fixtures", "classic_plain_golden.json")
TXT = os.path.join(ROOT, "tests", "fixtures", "classic_golden_text")   # readable copies, so a failure can say what changed
def lines(h):
    h = re.sub(r"<(style|script)\b.*?</\1>", "", h, flags=re.S)
    return [x.strip() for x in html.unescape(re.sub(r"<[^>]+>", "\n", h)).split("\n") if x.strip()]
out, text = {}, {}
for name, ch in FX["charts"].items():
    for L in ("en", "hi", "bi"):
        comp = compute(ch["input"], NOW)
        h = build_html(ch["input"], L, NOW, comp)[0]
        out[f"{name}/classic/{L}"] = hashlib.sha256(h.encode()).hexdigest(); text[f"{name}/classic/{L}"] = lines(h)
def txt_path(k): return os.path.join(TXT, k.replace("/", "_") + ".txt.gz")
if "--record" in sys.argv:
    json.dump(out, open(GOLD, "w"), indent=1); os.makedirs(TXT, exist_ok=True)
    for k, v in text.items():
        with gzip.open(txt_path(k), "wt", encoding="utf-8") as f: f.write("\n".join(v))
    print("recorded", len(out)); sys.exit(0)
gold = {k: v for k, v in json.load(open(GOLD)).items() if '/plain/' not in k}   # the plain report was retired
bad = [k for k in gold if out.get(k) != gold[k]]
for k in gold:
    print(("PASS " if k not in bad else "FAIL ") + k)
    if k in bad and os.path.exists(txt_path(k)):
        with gzip.open(txt_path(k), "rt", encoding="utf-8") as f: old = f.read().split("\n")
        d = [x for x in difflib.unified_diff(old, text[k], lineterm="", n=0) if x[:1] in "+-" and x[:3] not in ("+++", "---")]
        print("   " + ("\n   ".join(d[:12]) if d else "same text; only the HTML markup differs"))
print(f"\n{len(bad)} failed" if bad else "\nALL PASSED"); sys.exit(1 if bad else 0)
