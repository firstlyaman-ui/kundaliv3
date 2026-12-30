"""The shipped repository tree and the /api/source bundle must not carry book names, authors, translators,
source codes or chapter/verse citations (the sourced rule base stays in the private research library).
Third-party AGPL library code (vendor/) and the licence/attribution files are left as published upstream.
Also checks that /api/source ships only the current tree (no .git, no history, no tests or private files).
Run: /workspace/kundali-venv/bin/python tests/test_shipped_no_refs.py"""
import os, sys, io, zipfile, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
os.environ.setdefault("UNLOCK_TOKEN_SECRET", "t" * 32)
from refguard import find_refs

EXEMPT_PREFIX = ("vendor/",)                         # third-party AGPL library, kept unmodified
EXEMPT_FILES = {"LICENSE", "LICENSE-NOTES.md"}       # licence / attribution text required by the AGPL
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}")); cond or fails.append(name)

def scan(files):
    """files: iterable of (path, bytes). Returns {path: hits} for text files with hits."""
    bad, n = {}, 0
    for path, data in files:
        if path.startswith(EXEMPT_PREFIX) or path in EXEMPT_FILES: continue
        try: text = data.decode("utf-8")
        except UnicodeDecodeError: continue            # images and other binaries
        n += 1
        hits = find_refs(text)
        if hits: bad[path] = hits
    return bad, n

# 1) current repository tree (what is committed and pushed)
tracked = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")
files = [(p, open(os.path.join(ROOT, p), "rb").read()) for p in tracked if p and os.path.isfile(os.path.join(ROOT, p))]
bad, n = scan(files)
check(f"repo tree clean ({n} text files scanned)", not bad, str(bad)[:600])

# 2) the AGPL source bundle served at /api/source
import app
resp = app.source()
z = zipfile.ZipFile(io.BytesIO(resp.body))
names = z.namelist()
bad, n = scan((nm, z.read(nm)) for nm in names)
check(f"/api/source bundle clean ({n} text files scanned)", not bad, str(bad)[:600])
check("/api/source has no git data", not any(nm == ".git" or nm.startswith(".git/") or "/.git/" in nm for nm in names))
check("/api/source has no tests, samples, screens or secrets",
      not any(nm.split("/")[0] in ("tests", "samples", "screens", ".vercel", ".env") or "secret" in nm.lower() for nm in names))
check("/api/source ships plain shared interpretation", "kundali/books/plain_reading.py" in names)
check("/api/source excludes retired report renderer", not any(nm.startswith(("kundali/detail/","kundali/classic/")) for nm in names))

# 3) the guard itself works (synthetic strings built at runtime, so no names are stored in this file)
check("guard catches a chapter/verse cite", bool(find_refs("see ch" + ". 12, " + "sl" + "oka 4")))
check("guard ignores ordinary words", not find_refs("a big chapter of life · जातक ऊर्जावान होता है · plain · ₹399"))
print(f"\n{len(fails)} failed" if fails else "\nALL PASSED"); sys.exit(1 if fails else 0)
