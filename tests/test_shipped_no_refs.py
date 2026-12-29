"""The shipped repository tree and the /api/source bundle must not carry book names, authors, translators,
source codes or chapter/verse citations (the sourced rule base stays in the private research library).
Third-party AGPL library code (vendor/) and the licence/attribution files are left as published upstream.
Also checks that /api/source ships only the current tree (no .git, no history, no tests or private files).
Run: /workspace/kundali-venv/bin/python tests/test_shipped_no_refs.py"""
import os, sys, io, zipfile, subprocess, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
os.environ.setdefault("UNLOCK_TOKEN_SECRET", "t" * 32)
from kundali.detail.refguard import find_refs

EXEMPT_PREFIX = ("vendor/",)                         # third-party AGPL library, kept unmodified
EXEMPT_FILES = {"LICENSE", "LICENSE-NOTES.md"}       # licence / attribution text required by the AGPL
# The new report includes a tiny public methodology bibliography. Exact-line
# hashes bind approval to the reviewed public links/attribution, not an entire
# file or any future private source excerpt.
PUBLIC_CITATION_LINES = {
    "kundali/unified/report.py": {
        "90c4b8c38f68dc5897e55717708ab837dd7d7b06b222cbef6665349281707e93",
        "376802862c13ebae6dc3eec47b164b582dbb708a455ba48791891d3e905eec0f",
    },
    "kundali/unified/interpretation.py": {
        "c23526678a652d2bd1ca655f61eb237061c9c8f917380a6c8a8fc0f20766ad98",
        "6d1b5fc47f18a7ef8695197296a7174929a1cdd750ca66734da20b8b0773274e",
        "f7521780bb006fee358ec40ff0bb00a66fb5f7523fa20a277327c03b6ffa6446",
        "cb6048c1eb19a693462db2d8a264a95a8c9ea1121ba40ab01536fdcc6a1a080a",
        "9d33b49fac45e61a9138d89faaf7d3e18dd76a9f0a306667da67bcfaf7db4819",
        "a7498478c2603d908abef7099c74ca5b280a6bd306f96f796023d7c5274a7a3a",
    },
}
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
        allowed = PUBLIC_CITATION_LINES.get(path, set())
        if allowed:
            text = "\n".join(line for line in text.splitlines() if hashlib.sha256(line.encode()).hexdigest() not in allowed)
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
check("/api/source has the rule data", "kundali/detail/kb_detail.json" in names)

# 3) the guard itself works (synthetic strings built at runtime, so no names are stored in this file)
check("guard catches a chapter/verse cite", bool(find_refs("see ch" + ". 12, " + "sl" + "oka 4")))
check("public allowlist still rejects unreviewed citations",bool(scan([("kundali/unified/report.py",("see ch"+". 12").encode())])[0]))
check("guard ignores ordinary words", not find_refs("a big chapter of life · जातक ऊर्जावान होता है · plain · ₹399"))
print(f"\n{len(fails)} failed" if fails else "\nALL PASSED"); sys.exit(1 if fails else 0)
