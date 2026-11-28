"""Every report version is its own paid product: V2 ₹499, V2.1 ₹499, V3 original ₹251, V3 new ₹351, V4 ₹451, V5 ₹551, V6 simple report ₹651.
An unlock opens that version only. Old v3orig unlocks keep working. V6 full text is gated server-side.
Local store only, fictional chart, made-up UTRs.
Run: /workspace/kundali-venv/bin/python tests/test_version_pricing.py"""
import os, sys, tempfile, secrets, re, struct, zlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
os.environ.pop("BLOB_READ_WRITE_TOKEN", None); os.environ.pop("VERCEL", None)
for k in ("RAZORPAY_KEY_ID", "RAZORPAY_KEY_SECRET"): os.environ.pop(k, None)
os.environ["KV3_LOCAL_STORE"] = tempfile.mkdtemp(prefix="kv3price_")
os.environ["UNLOCK_TOKEN_SECRET"] = secrets.token_hex(16); os.environ["ADMIN_PASSWORD"] = pw = secrets.token_hex(8)
os.environ["UPI_ID"] = "test@ybl"; os.environ["PAYMENT_MODE"] = "upi"
import pay, upi
def _chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
PNG = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)) + _chunk(b"IDAT", zlib.compress(b"\0\0\0\0")) + _chunk(b"IEND", b"")
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}")); cond or fails.append(name)

PRODS = ["v2", "v21", "v3orig", "v3", "v4", "v5", "v6"]
WANT = {"v2": 49900, "v21": 49900, "v3orig": 25100, "v3": 35100, "v4": 45100, "v5": 55100, "v6": 65100}
check("price table", pay.PRICES == WANT, str(pay.PRICES))
check("only the retired upgrade is legacy", pay.LEGACY_PRICES == {"upg": 14800})
check("each product grants itself", all(pay.GRANT[p] == p for p in PRODS))
for p in PRODS: check(f"no-coupon price {p}", upi.price("", p) == (WANT[p], None, None))

A, B = "A" * 24, "B" * 24
tok = {p: pay.issue_unlock(A, "t", p)[0] for p in PRODS}
for p in PRODS:
    check(f"{p} token opens {p} only", [q for q in PRODS if pay.check_unlock(tok[p], A, q)] == [p])
    check(f"{p} token is chart-bound", not pay.check_unlock(tok[p], B, p))
legacy = pay._sign({"h": A, "exp": 9999999999, "langs": "en,hi,bi", "pid": "old"}, "unlock")
check("legacy token (no v) opens V3 new only", [q for q in PRODS if pay.check_unlock(legacy, A, q)] == ["v3"])
q = pay.sign_quote("v6", 65100, A)
check("quote for v6 opens 65100", pay.open_quote(q)["a"] == 65100)
check("quote cannot exceed the product price", pay.open_quote(pay.sign_quote("v3orig", 65100, A)) is None)
tk = pay.sign_v6_ticket(A)
check("v6 ticket opens", pay.open_v6_ticket(tk) and pay.open_v6_ticket(tk)["h"] == A)
check("unlock token is not a v6 ticket", pay.open_v6_ticket(tok["v6"]) is None)

assert upi.save_coupon("SHUBH10", "percent", 10) == "ok"
assert upi.save_coupon("FLAT50", "flat", 50) == "ok"
for p in PRODS:
    for c in ("SHUBH10", "FLAT50"):
        got, terms, err = upi.price(c, p)
        check(f"coupon {c} on {p} is whole rupees and below list", err is None and got % 100 == 0 and 0 < got < WANT[p], str(got))
check("FLAT50 on v6 = ₹601", upi.price("FLAT50", "v6")[0] == 60100)
check("unknown coupon gives full price + error", upi.price("NOPE", "v6") == (65100, None, "unknown"))
for i, p in enumerate(PRODS):
    h = chr(67 + i) * 24
    rid = upi.create_request(h, "T", f"90000000010{i}", "", PNG, WANT[p], None, p)
    check(f"{p} UPI request at ₹{WANT[p]//100}", upi.decide(rid, "approved")[0] == "ok")
    st = upi.status(rid)
    check(f"approved {p} request issues a {p} token", st.get("ver") == p and pay.token_ver(st["token"], h) == p)
    try: upi.create_request(h, "T", f"90000000020{i}", "", PNG, WANT[p] + 100, None, p); over = False
    except ValueError: over = True
    check(f"{p} request above list price refused", over)

import subprocess, time, requests as rq
port = 8000 + secrets.randbelow(900)
srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "app:app", "--port", str(port), "--log-level", "warning"], cwd=ROOT, env=os.environ)
try:
    base = f"http://127.0.0.1:{port}"
    for _ in range(100):
        try: rq.get(base + "/api/pay/config", timeout=1); break
        except Exception: time.sleep(0.3)
    R = dict(name="Test Person", gender="M", date="1992-02-02", time="07:15", lat=19.076, lon=72.8777, tz_name="Asia/Kolkata", place="Mumbai", lang="en")
    R2 = {**R, "name": "Other Person"}
    from app import ReportReq
    bh = pay.bind_hash(ReportReq(**R)); bh2 = pay.bind_hash(ReportReq(**R2))
    T = {p: pay.issue_unlock(bh, "x", p)[0] for p in PRODS}
    T2 = {p: pay.issue_unlock(bh2, "x", p)[0] for p in PRODS}
    def post(path, j, tk=None, **kw):
        return rq.post(base + path, json=j, headers={"X-Unlock-Token": tk} if tk else {}, timeout=180, **kw)
    cfg = rq.get(base + "/api/pay/config").json()
    check("config prices", cfg.get("prices") == {"v2": "499", "v21": "499", "v3orig": "251", "v3": "351", "v4": "451", "v5": "551", "v6": "651"}, str(cfg.get("prices")))
    Q = lambda prod, tk=None, coupon="": post("/api/upi/quote", {"report": {**R, "ver": prod}, "product": prod, "coupon": coupon}, tk)
    for p in PRODS:
        j = Q(p).json()
        check(f"quote {p} = ₹{WANT[p]//100}", j.get("final") == str(WANT[p] // 100) and j.get("paise") == WANT[p] and j.get("product") == p, str(j))
        img = rq.get(base + "/api/upi/qr.svg", params={"q": j["q"]})
        check(f"QR amount {p}", img.status_code == 200 and img.headers.get("X-UPI-Amount") == str(WANT[p] // 100) and img.headers.get("X-UPI-Product") == p)
    check("retired upgrade not on sale", Q("upg").status_code in (400, 422))
    r = Q("v3orig", T["v3orig"])
    check("v3orig holder cannot buy v3orig again", r.status_code == 400 and r.json().get("error") == "already_v3orig")
    ok = True
    for have, want in (("v3orig", "v6"), ("v6", "v3orig"), ("v5", "v4"), ("v3", "v5")):
        r = Q(want, T[have])
        if r.status_code != 200 or r.json().get("final") != str(WANT[want] // 100): ok = False; print("  ", have, want, r.status_code, r.text[:100])
    check("holding one version never removes another from sale", ok)
    check("coupon on v4 ₹406", Q("v4", coupon="SHUBH10").json().get("final") == "406", str(Q("v4", coupon="SHUBH10").json().get("final")))
    bad = Q("v6", coupon="NOPE").json()
    check("bad coupon: full v6 price + message", bad.get("final") == "651" and bad.get("coupon_message"))
    qq = Q("v6").json()
    check("QR forged quote refused", rq.get(base + "/api/upi/qr.svg", params={"q": qq["q"][:-4] + "AAAA"}).status_code == 400)

    terms = rq.get(base + "/terms").text + rq.get(base + "/refund").text
    check("Terms list every price", all(s in terms for s in ("V2 ₹499", "V2.1 ₹499", "₹251", "₹351", "₹451", "₹551", "₹651")) and "Seven report versions" in terms and "one version only" in terms or "opens that version only" in terms)
    check("Terms keep no-refund and own-risk", "entertainment purposes only" in terms and "Purchase at your own risk" in terms and "no refund" in terms.lower())
    home = rq.get(base + "/").text
    check("home: every price next to its version", all(f'data-pr="{p}">· ₹{WANT[p]//100}' in home for p in PRODS))
    check("home: no version tab bar, no 'not on sale'", 'class="vnav"' not in home and "not on sale" not in home and "Only V3 original is on sale" not in home)
    check("home: V6 label", "V6 Simple report (no charts, no jargon)" in home and "V6 सरल रिपोर्ट" in home)

    ENG = {"v2", "v21", "v3orig", "v3", "v4", "v5"}
    for have in sorted(ENG):
        for ask in sorted(ENG):
            r = post("/api/report", {**R, "ver": ask}, T[have])
            full = r.headers.get("X-KV3-Access") == "full"
            check(f"{have} token + ask {ask}: " + ("full" if have == ask else "preview only"), full == (have == ask) and r.headers.get("X-KV3-Ver") == ask, str(dict(r.headers)))
    # V2 / V2.1: server-built, gated like V3-V5; one price, two separate products
    for ver in ("v2", "v21"):
        pv = post("/api/report", {**R, "ver": ver, "lang": "bi"}); fv = post("/api/report", {**R, "ver": ver, "lang": "bi"}, T[ver])
        check(f"{ver} locked preview: price ₹499, own product, cover and birth details only",
              "Unlock full report · ₹499" in pv.text and f'data-product="{ver}"' in pv.text and 'id="v2jp"' in pv.text and "REPORT VERSION" in pv.text
              and 'id="hi_nature"' not in pv.text and 'id="en_career"' not in pv.text and "tech_" not in pv.text and len(pv.text) < len(fv.text) * 0.5, str(len(pv.text)))
        check(f"{ver} locked preview sends no chapter text", all(w not in pv.text for w in ("In simple words", "सरल शब्दों में", "Suggestion:", "सुझाव:", 'class="sujhav"', 'class="saral"', "sade sati")))
        check(f"{ver} full report: Hindi first, then English, contents, North chart, brand", fv.headers.get("X-KV3-Access") == "full"
              and fv.text.find('id="hi_nature"') != -1 and fv.text.find('id="hi_nature"') < fv.text.find('id="en_nature"')
              and "SHUBHAM KEDIA · ASTROLOGER" in fv.text and ("REPORT VERSION 2 · संस्करण 2" in fv.text or "REPORT VERSION 2.1 · संस्करण 2.1" in fv.text)
              and 'id="toc"' in fv.text and "<svg" in fv.text)
        check(f"{ver} full report carries no private reading text", not any(w in fv.text.lower() for w in ("ram chandra", "monica", "prabhav", "preeti", "surabhi", "kedia's family")))
    f21 = post("/api/report", {**R, "ver": "v21", "lang": "bi"}, T["v21"]).text; f2 = post("/api/report", {**R, "ver": "v2", "lang": "bi"}, T["v2"]).text
    check("V2.1 has the extra chapters and technical part; V2 has not", 'id="en_yogas"' in f21 and 'id="tech_shadbala"' in f21 and 'id="en_yogas"' not in f2 and "tech_shadbala" not in f2)
    r = post("/api/report", {**R, "ver": "v4"}, T2["v4"])
    check("another chart's V4 token gives preview", r.headers.get("X-KV3-Access") == "preview")
    r = post("/api/report", {**R, "ver": "v3orig"}, T["v3orig"])
    check("existing v3orig unlock still opens v3orig", r.headers.get("X-KV3-Ver") == "v3orig" and r.headers.get("X-KV3-Access") == "full")
    r = post("/api/report", {**R, "ver": "v5"})
    check("locked preview names the right price", "Unlock full report · ₹551" in r.text and 'data-product="v5"' in r.text)
    check("report v6 is not built on the server", post("/api/report", {**R, "ver": "v6"}).status_code == 400)

    # V6: gated full text
    k0 = post("/api/v6/ticket", {**R, "ver": "v6"})
    check("v6 ticket: no token = 402", k0.status_code == 402)
    check("v6 ticket: V5 token = 402", post("/api/v6/ticket", {**R, "ver": "v6"}, T["v5"]).status_code == 402)
    check("v6 ticket: V6 token for another chart = 402", post("/api/v6/ticket", {**R, "ver": "v6"}, T2["v6"]).status_code == 402)
    k1 = post("/api/v6/ticket", {**R, "ver": "v6"}, T["v6"])
    check("v6 ticket: V6 token = 200", k1.status_code == 200 and k1.json().get("k"))
    js = rq.get(base + "/api/v6/full.js", params={"k": k1.json()["k"]})
    check("full.js with ticket", js.status_code == 200 and "KV3G1" in js.text and "renderEnglish" in js.text and js.headers.get("cache-control", "").startswith("no-store"))
    check("full.js without ticket = 402", rq.get(base + "/api/v6/full.js").status_code == 402 and "renderEnglish" not in rq.get(base + "/api/v6/full.js").text)
    check("full.js with a forged ticket = 402", rq.get(base + "/api/v6/full.js", params={"k": T["v6"]}).status_code == 402)
    pub = rq.get(base + "/v6/engine.js")
    check("public engine.js is the preview only", pub.status_code == 200 and "preview" in pub.text and "renderEnglish" not in pub.text and "RISING_PROFILES" not in pub.text)
    check("full text file is not served as a static path", rq.get(base + "/v6/full.js").status_code in (404, 405) and "renderEnglish" not in rq.get(base + "/v6/full.js").text)
    check("/v6 serves the main form", "KundaliV3" in rq.get(base + "/v6").text and 'class="vlist"' in rq.get(base + "/v6").text)
    r = post("/api/pdf", {**R, "ver": "v6"}, T["v6"]); check("v6 PDF is client print (501)", r.status_code == 501)
    r = post("/api/pdf", {**R, "ver": "v4"}); check("no token cannot fetch PDF", r.status_code in (402, 403))
    r = post("/api/pdf", {**R, "ver": "v3orig"}, T["v5"]); check("a V5 token cannot fetch the v3orig PDF", r.status_code in (402, 403), str(r.status_code))

    s_ = rq.Session(); H = {"origin": base}
    t_ = re.search(r'name="csrf" value="([^"]+)"', s_.get(base + "/admin").text)[1]
    check("admin login", s_.post(base + "/admin/login", data={"password": pw, "csrf": t_}, headers=H, allow_redirects=False).status_code == 303)
    page = s_.get(base + "/admin").text
    check("admin lists every version price", all(f"₹{WANT[p]//100}" in page for p in PRODS))
finally:
    srv.terminate()
print(f"\n{len(fails)} failed" if fails else "\nALL PASSED"); sys.exit(1 if fails else 0)
