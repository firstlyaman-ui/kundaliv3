"""Run every test file and stop with an error if any fails.
Run: python tests/run_all.py          (all Python tests, plus the Node test when node is installed)
     KV3_BROWSER_TESTS=1 python tests/run_all.py   (also the browser test; needs Playwright and Chromium)
Each test runs in its own process, so one test's settings never leak into the next."""
import os, sys, subprocess, shutil, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BROWSER = {"test_audit_browser.py", "test_v7_sheet_toggle.py", "test_unlock_reopen.py", "test_marital_status_browser.py"}
only = [a for a in sys.argv[1:] if not a.startswith("-")]

def run(cmd, name):
    t = time.time()
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=1800)
    out = (r.stdout or "") + (r.stderr or "")
    bad = [l for l in out.splitlines() if l.startswith("FAIL")]
    ok = r.returncode == 0 and not bad
    print(f"{'ok  ' if ok else 'FAIL'} {name} ({time.time() - t:.0f}s)", flush=True)
    if not ok:
        print("\n".join(out.splitlines()[-40:]), flush=True)
    return ok

results = []
for f in sorted((ROOT / "tests").glob("test_*.py")):
    if only and f.stem not in only and f.name not in only: continue
    if f.name in BROWSER and not os.environ.get("KV3_BROWSER_TESTS"):
        print(f"skip {f.name} (set KV3_BROWSER_TESTS=1 to run it)"); continue
    results.append(run([sys.executable, str(f)], f.name))
node = shutil.which("node")
for f in sorted((ROOT / "tests").glob("test_*.js")):
    if only and f.stem not in only and f.name not in only: continue
    if node: results.append(run([node, str(f)], f.name))
    else: print(f"skip {f.name} (node is not installed)")
print(f"\n{results.count(False)} of {len(results)} test files failed" if False in results else f"\nALL {len(results)} TEST FILES PASSED")
sys.exit(0 if results and all(results) else 1)
