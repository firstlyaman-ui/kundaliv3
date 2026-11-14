"""V5 must not change V3 or V4 output. Golden SHA-256 of V3 and V4 report HTML for the fixture charts, recorded from
master before V5 (tests/fixtures/v3v4_golden.json). Regenerate only on purpose: python tests/test_v3v4_regression.py --record
Run: /workspace/kundali-venv/bin/python tests/test_v3v4_regression.py"""
import os, sys, json, hashlib, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
os.environ.setdefault("UNLOCK_TOKEN_SECRET", "t" * 32)
from kundali.v4.report_v4 import build_html_v4
from kundali.report import build_html
from kundali.report import compute
FX = json.load(open(os.path.join(ROOT, "tests", "fixtures", "v4_independent.json")))
NOW = dt.datetime(*FX["now"])
GOLD = os.path.join(ROOT, "tests", "fixtures", "v3v4_golden.json")
out = {}
for name, ch in FX["charts"].items():
    for L in ("en", "hi", "bi"):
        comp = compute(ch["input"], NOW)
        out[f"{name}/v4/{L}"] = hashlib.sha256(build_html_v4(ch["input"], L, NOW, comp)[0].encode()).hexdigest()
        out[f"{name}/v3/{L}"] = hashlib.sha256(build_html(ch["input"], L, NOW, comp)[0].encode()).hexdigest()
if "--record" in sys.argv:
    json.dump(out, open(GOLD, "w"), indent=1); print("recorded", len(out)); sys.exit(0)
gold = json.load(open(GOLD)); bad = [k for k in gold if out.get(k) != gold[k]]
for k in gold: print(("PASS " if k not in bad else "FAIL ") + k)
print(f"\n{len(bad)} failed" if bad else "\nALL PASSED"); sys.exit(1 if bad else 0)
