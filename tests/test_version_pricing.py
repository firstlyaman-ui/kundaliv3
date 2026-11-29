"""Final lineup, each its own paid product: V2 (V2 + V2.1) ₹499, V3 (original + new) ₹351, V4+V5 ₹599, V6 simple ₹299, V7 life book ₹699.
An unlock opens that version only. Old unlocks map to the combined version (V2.1 -> V2, V3 original/new -> V3, V4/V5/upg -> V4+V5).
V6 full text is gated server-side; V7 is server-built and gated like the others.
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

PRODS = ["v2", "v3", "v45", "v6", "v7"]
WANT = {"v2": 49900, "v3": 35100, "v45": 59900, "v6": 29900, "v7": 69900}
OLD = {"v21": "v2", "v3orig": "v3", "v4": "v45", "v5": "v45", "upg": "v45"}
check("price table", pay.PRICES == WANT, str(pay.PRICES))
check("retired products kept only as legacy prices", set(pay.LEGACY_PRICES) == {"upg", "v21", "v3orig", "v4", "v5"})
check("each product grants itself", all(pay.GRANT[p] == p for p in PRODS))
check("retired products grant the combined version", all(pay.GRANT[o] == n for o, n in OLD.items()))
check("canon maps paths and names", [pay.canon(x) for x in ("v2.1", "v3new", "V5", "v7", "nope")] == ["v2", "v3", "v45", "v7", None])
for p in PRODS: check(f"no-coupon price {p}", upi.price("", p) == (WANT[p], None, None))

A, B = "A" * 24, "B" * 24
tok = {p: pay.issue_unlock(A, "t", p)[0] for p in PRODS}
for p in PRODS:
    check(f"{p} token opens {p} only", [q for q in PRODS if pay.check_unlock(tok[p], A, q)] == [p])
    check(f"{p} token is chart-bound", not pay.check_unlock(tok[p], B, p))
for o, n in OLD.items():
    old = pay._sign({"h": A, "exp": 9999999999, "langs": "en,hi,bi", "pid": "old", "v": o}, "unlock")
    check(f"old {o} token opens {n} only", [q for q in PRODS if pay.check_unlock(old, A, q)] == [n])
legacy = pay._sign({"h": A, "exp": 9999999999, "langs": "en,hi,bi", "pid": "old"}, "unlock")
check("legacy token (no v) opens V3 only", [q for q in PRODS if pay.check_unlock(legacy, A, q)] == ["v3"])
q = pay.sign_quote("v7", 69900, A)
check("quote for v7 opens 69900", pay.open_quote(q)["a"] == 69900)
check("quote cannot exceed the product price", pay.open_quote(pay.sign_quote("v6", 69900, A)) is None)
tk = pay.sign_v6_ticket(A)
check("v6 ticket opens", pay.open_v6_ticket(tk) and pay.open_v6_ticket(tk)["h"] == A)
check("unlock token is not a v6 ticket", pay.open_v6_ticket(tok["v6"]) is None)

assert upi.save_coupon("SHUBH10", "percent", 10) == "ok"
assert upi.save_coupon("FLAT50", "flat", 50) == "ok"
for p in PRODS:
    for c in ("SHUBH10", "FLAT50"):
        got, terms, err = upi.price(c, p)
        check(f"coupon {c} on {p} is whole rupees and below list", err is None and got % 100 == 0 and 0 < got < WANT[p], str(got))
check("FLAT50 on v6 = ₹249", upi.price("FLAT50", "v6")[0] == 24900)
check("unknown coupon gives full price + error", upi.price("NOPE", "v7") == (69900, None, "unknown"))
for i, p in enumerate(PRODS):
    h = chr(67 + i) * 24
    rid = upi.create_request(h, "T", f"90000000010{i}", "", PNG, WANT[p], None, p)
    check(f"{p} UPI request at ₹{WANT[p]//100}", upi.decide(rid, "approved")[0] == "ok")
    st = upi.status(rid)
    check(f"approved {p} request issues a {p} token", st.get("ver") == p and pay.token_ver(st["token"], h) == p)
    try: upi.create_request(h, "T", f"90000000020{i}", "", PNG, WANT[p] + 100, None, p); over = False
    except ValueError: over = True
    check(f"{p} request above list price refused", over)
# an old pending UPI request (made before the lineup change) approves into the combined version
import json as _json
for i, (o, n) in enumerate(OLD.items()):
    h = chr(80 + i) * 24
    rid = upi.new_id(); st_ = upi.store()
    st_.put(f"kv3/req/{rid}/r.json", _json.dumps({"id": rid, "ts": 1, "h": h, "name": "T", "utr": f"80000000000{i}", "contact": "", "amount": "1",
            "paise": 100, "list_price": pay.ALL_PRICES[o] // 100, "coupon": None, "shot": "png", "product": o, "grants": o}).encode(), "application/json")
    st_.put(f"kv3/req/{rid}/shot.png", PNG, "image/png")
    upi.claim_utr(st_, f"80000000000{i}", rid)
    dec = upi.decide(rid, "approved")[0]; st = upi.status(rid)
    check(f"old pending {o} request approves into {n}", dec == "ok" and st.get("ver") == n and pay.token_ver(st["token"], h) == n, str((dec, st.get("ver"))))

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
    check("V7 events/questionnaire are not part of the chart fingerprint",
          bh == pay.bind_hash(ReportReq(**R, ver="v7", events=[{"kind": "job", "year": 2015, "month": 3, "certainty": "sure"}], life={"marital": "married"})))
    check("V7 feedback ticks are not part of the chart fingerprint",
          bh == pay.bind_hash(ReportReq(**R, ver="v7", feedback=[{"kind": "job", "year": 2015, "month": 3}])))
    check("V7 calc options and failed ticks are not part of the chart fingerprint",
          bh == pay.bind_hash(ReportReq(**R, ver="v7", v7_calc={"ayanamsa": "raman", "node": "true", "year": "360"},
                                       failed=[{"kind": "job", "year": 2015, "month": 3}])))
    T = {p: pay.issue_unlock(bh, "x", p)[0] for p in PRODS}
    T2 = {p: pay.issue_unlock(bh2, "x", p)[0] for p in PRODS}
    TOLD = {o: pay._sign({"h": bh, "exp": int(time.time()) + 3600, "langs": "en,hi,bi", "pid": "old", "v": o}, "unlock") for o in OLD}
    def post(path, j, tk=None, **kw):
        return rq.post(base + path, json=j, headers={"X-Unlock-Token": tk} if tk else {}, timeout=240, **kw)
    cfg = rq.get(base + "/api/pay/config").json()
    check("config prices", cfg.get("prices") == {"v2": "499", "v3": "351", "v45": "599", "v6": "299", "v7": "699"}, str(cfg.get("prices")))
    Q = lambda prod, tk=None, coupon="": post("/api/upi/quote", {"report": {**R, "ver": prod}, "product": prod, "coupon": coupon}, tk)
    for p in PRODS:
        j = Q(p).json()
        check(f"quote {p} = ₹{WANT[p]//100}", j.get("final") == str(WANT[p] // 100) and j.get("paise") == WANT[p] and j.get("product") == p, str(j))
        img = rq.get(base + "/api/upi/qr.svg", params={"q": j["q"]})
        check(f"QR amount {p}", img.status_code == 200 and img.headers.get("X-UPI-Amount") == str(WANT[p] // 100) and img.headers.get("X-UPI-Product") == p)
    for o, n in OLD.items():
        j = Q(o).json()
        check(f"asking for retired {o} quotes the combined {n}", j.get("product") == n and j.get("paise") == WANT[n], str(j)[:200])
    r = Q("v3", T["v3"])
    check("v3 holder cannot buy v3 again", r.status_code == 400 and r.json().get("error") == "already_v3")
    r = Q("v3", TOLD["v3orig"])
    check("old v3orig holder cannot buy V3 combined again", r.status_code == 400 and r.json().get("error") == "already_v3")
    r = Q("v45", TOLD["v4"])
    check("old v4 holder already has V4+V5", r.status_code == 400 and r.json().get("error") == "already_v45")
    ok = True
    for have, want in (("v3", "v6"), ("v6", "v3"), ("v45", "v7"), ("v7", "v45"), ("v2", "v3")):
        r = Q(want, T[have])
        if r.status_code != 200 or r.json().get("final") != str(WANT[want] // 100): ok = False; print("  ", have, want, r.status_code, r.text[:100])
    check("holding one version never removes another from sale", ok)
    check("coupon on v45 ₹539", Q("v45", coupon="SHUBH10").json().get("final") == "539", str(Q("v45", coupon="SHUBH10").json().get("final")))
    bad = Q("v6", coupon="NOPE").json()
    check("bad coupon: full v6 price + message", bad.get("final") == "299" and bad.get("coupon_message"))
    qq = Q("v6").json()
    check("QR forged quote refused", rq.get(base + "/api/upi/qr.svg", params={"q": qq["q"][:-4] + "AAAA"}).status_code == 400)
    # demo unlocks only exist with no payment method configured: check them in-process with UPI switched off
    import app as _app, upi as _upi
    from fastapi.testclient import TestClient
    _da = _upi.demo_allowed; _upi.demo_allowed = lambda: True
    try:
        tc = TestClient(_app.app)
        d = tc.post("/api/pay/demo?product=v7", json={**R, "ver": "v7"}).json()
        check("demo unlock issues a v7 token", d.get("ver") == "v7" and pay.token_ver(d["token"], bh) == "v7", str(d)[:200])
        d = tc.post("/api/pay/demo?product=v5", json={**R, "ver": "v5"}).json()
        check("demo unlock for retired v5 issues V4+V5", d.get("ver") == "v45", str(d)[:200])
    finally:
        _upi.demo_allowed = _da
    check("demo unlock refused while UPI is configured", post("/api/pay/demo?product=v7", {**R, "ver": "v7"}).status_code == 403)

    terms = rq.get(base + "/terms").text + rq.get(base + "/refund").text
    check("Terms list every price", all(x in terms for x in ("V2 ₹499", "V3 ₹351", "V4+V5 ₹599", "₹299", "₹699")) and "Five report versions" in terms and "opens that version only" in terms)
    check("Terms explain old unlocks and V7 limits", "earlier V3 original or V3 new unlock opens V3" in terms and "never stored" in terms and "no prediction of death" in terms and "unlock token" in terms and "±2 hours" in terms)
    check("Terms keep no-refund and own-risk", "entertainment purposes only" in terms and "Purchase at your own risk" in terms and "no refund" in terms.lower())
    check("Terms drop old prices", not any(x in terms for x in ("₹251", "₹451", "₹551", "₹651", "Seven report versions")))
    home = rq.get(base + "/").text
    check("home: every price next to its version", all(f'data-pr="{p}">· ₹{WANT[p]//100}' in home for p in PRODS))
    order = [home.find(f'data-v="{p}"><b>') for p in PRODS]
    check("home: selector order V2, V3, V4+V5, V6, V7", all(x > 0 for x in order) and order == sorted(order), str(order))
    check("home: retired versions not offered", all(f'data-v="{o}"' not in home for o in ("v21", "v3orig", "v4", "v5")))
    check("home: V6 has no 30-page claim", "30-page" not in home and "30 पृष्ठ" not in home and "about 4 printed pages" in home)
    check("home: V7 form fields", 'id="v7box"' in home and 'id="evlist"' in home and 'id="lq_marital"' in home and "±2 hours" in home and "evc" in home)
    check("home: V7 advanced calc options", 'id="v7_ayanamsa"' in home and 'id="v7_node"' in home and 'id="v7_year"' in home)
    check("home: V6 label + Hindi", "V6 Simple report (no charts, no jargon)" in home and "V6 सरल रिपोर्ट" in home and "V7 जीवन-पुस्तक" in home)
    for path in ("/v2", "/v21", "/v2.1", "/v3", "/v3new", "/v3orig", "/v4", "/v5", "/v45", "/v6", "/v7"):
        rr = rq.get(base + path)
        check(f"path {path} serves the form", rr.status_code == 200 and 'class="vlist"' in rr.text)

    SRV = ["v2", "v3", "v45", "v7"]
    for have in SRV:
        for ask in SRV:
            r = post("/api/report", {**R, "ver": ask}, T[have])
            full = r.headers.get("X-KV3-Access") == "full"
            check(f"{have} token + ask {ask}: " + ("full" if have == ask else "preview only"), full == (have == ask) and r.headers.get("X-KV3-Ver") == ask, str(dict(r.headers))[:200])
    for o, n in OLD.items():
        r = post("/api/report", {**R, "ver": o}, TOLD[o])
        check(f"old {o} unlock + old path name opens {n} in full", r.headers.get("X-KV3-Ver") == n and r.headers.get("X-KV3-Access") == "full")
        r = post("/api/report", {**R, "ver": n}, TOLD[o])
        check(f"old {o} unlock opens {n} in full", r.headers.get("X-KV3-Access") == "full")
    # V2 combined = V2.1 content (all V2 chapters + extras + technical part), V2 label
    pv = post("/api/report", {**R, "ver": "v2", "lang": "bi"}); fv = post("/api/report", {**R, "ver": "v2", "lang": "bi"}, T["v2"])
    check("v2 locked preview: ₹499, cover and birth details only", "Unlock full report · ₹499" in pv.text and 'data-product="v2"' in pv.text and 'id="v2jp"' in pv.text
          and 'id="hi_nature"' not in pv.text and "tech_" not in pv.text and len(pv.text) < len(fv.text) * 0.5)
    check("v2 locked preview sends no chapter text", all(w not in pv.text for w in ("In simple words", "सरल शब्दों में", "Suggestion:", "सुझाव:", 'class="sujhav"', 'class="saral"')))
    check("v2 combined: Hindi first, every V2 chapter plus V2.1 extras and technical part", fv.text.find('id="hi_nature"') != -1 and fv.text.find('id="hi_nature"') < fv.text.find('id="en_nature"')
          and 'id="en_yogas"' in fv.text and 'id="tech_shadbala"' in fv.text and 'id="en_career"' in fv.text and 'id="appx"' in fv.text and "REPORT VERSION 2 (V2 + V2.1)" in fv.text)
    check("v2 full report carries no private reading text", not any(w in fv.text.lower() for w in ("ram chandra", "monica", "prabhav", "preeti", "surabhi", "vaibhav", "kedia's family")))
    # V3 combined
    f3 = post("/api/report", {**R, "ver": "v3"}, T["v3"]).text
    check("v3 combined: verification table + method notes + dual-engine badge", 'id="satyapan"' in f3 and "3.10" in f3 and "Method of calculation" in f3 and "Dual-engine verified" in f3 and "PyJHora" in f3)
    check("v3 combined: new wording (Disclaimer block, copyright) kept", "Purchase at your own risk" in f3 and "All rights reserved" in f3)
    # V4+V5
    f45 = post("/api/report", {**R, "ver": "v45"}, T["v45"]).text
    check("v45: Part A (V4) before Part B (V5)", 0 < f45.find('id="partA"') < f45.find('id="partB"') < f45.find('id="bhava"') and 'id="simple1"' in f45 and 'id="simple15"' in f45)
    check("v45: V5 deep sections, 10-year windows, glossary, method", all(f'id="{k}"' in f45 for k in ("timing", "glossary", "method", "yoga", "dasha")))
    check("v45: one disclaimer", f45.count('class="disc"') == 1, str(f45.count('class="disc"')))
    p45 = post("/api/report", {**R, "ver": "v45"})
    check("v45 preview: ₹599 and no Part A text", "₹599" in p45.text and 'data-product="v45"' in p45.text and 'id="partA"' not in p45.text)
    # V7
    p7 = post("/api/report", {**R, "ver": "v7"})
    check("v7 preview: ₹699, cover + glance + birth-time block, no timeline", p7.status_code == 200 and "₹699" in p7.text and 'data-product="v7"' in p7.text
          and 'id="glance"' in p7.text and 'id="janma"' in p7.text and 'id="years"' not in p7.text and 'class="yr' not in p7.text and 'id="events"' not in p7.text and 'id="summary"' not in p7.text and 'id="feedback"' not in p7.text and 'id="appendix"' not in p7.text and 'id="verify"' not in p7.text)
    f7 = post("/api/report", {**R, "ver": "v7"}, T["v7"])
    t7 = f7.text
    check("v7 full without events: says birth time was not checked", f7.headers.get("X-KV3-Access") == "full" and "has not yet been checked against your life" in t7)
    check("v7 is a written life book with brief/detailed toggle", 'class="lb-brief"' in t7 and 'data-kv3="view"' in t7 and "Your Life Book" in t7 and "Who you are" in t7)
    check("v7 has no reader-facing confidence scores or percentages", "Confidence:" not in t7 and "Fit score" not in t7 and "confidence level" not in t7.lower())
    check("v7 chapters of the life book",
          all(f'id="{k}"' in t7 for k in ("summary", "you", "past", "present", "future", "career", "marriage", "family", "health", "home", "travel", "peace", "timing", "remedies", "feedback", "method"))
          and "consult a doctor" in t7.lower()
          and any(s in t7 for s in ("strongly indicated", "a weaker indication", "a clear leaning", "difficult", "favourable"))
          and 'id="v7data"' in t7 and "Download a calendar of the key dates" in t7
          and "Five windows ahead" in t7 and "Three simple practices" in t7)
    check("v7 makes no death/disease claims", not any(w in t7.lower() for w in ("will die", "death will", "you will get cancer", "fatal", "you will have cancer")))
    check("v7 full report carries no private reading text", not any(w in t7.lower() for w in ("ram chandra", "monica", "prabhav", "preeti", "surabhi", "vaibhav", "kedia's family")))
    EV = [{"kind": "education", "year": 2013, "month": 5}, {"kind": "job", "year": 2014, "month": 8}, {"kind": "marriage", "year": 2019, "month": 2},
          {"kind": "move", "year": 2020, "month": 10}, {"kind": "child", "year": 2022, "month": 6}]
    LQ = {"job": "salaried", "marital": "married", "siblings": 1, "children": 1, "health": "none"}
    f7e = post("/api/report", {**R, "ver": "v7", "events": EV, "life": LQ}, T["v7"])
    te = f7e.text
    check("v7 with events: same unlock works (events not in fingerprint)", f7e.headers.get("X-KV3-Access") == "full")
    check("v7 with events: events listed and time check in plain words", "Events you entered" in te and ("was adjusted from" in te or "gently adjusted" in te or "already fitted well, so it was kept" in te) and "Confidence:" not in te and "Fit score" not in te)
    check("v7 questionnaire used", "You are married" in te or "Marital status: married" in te)
    few = post("/api/report", {**R, "ver": "v7", "events": EV[:2]}, T["v7"]).text
    check("v7 with 2 events: needs at least 4", "please add at least 4 past events" in few)
    bad_ev = post("/api/report", {**R, "ver": "v7", "events": [{"kind": "lottery", "year": 2010}]}, T["v7"])
    check("v7 rejects unknown event kinds", bad_ev.status_code == 422)
    for L in ("hi", "bi"):
        tl = post("/api/report", {**R, "ver": "v7", "lang": L, "events": EV, "life": LQ}, T["v7"]).text
        check(f"v7 {L}: Hindi text", "जीवन-पुस्तक" in tl and "साल-दर-साल" in tl and ("अपने जीवन से मिलाएँ" in tl))
    r = post("/api/report", {**R, "ver": "v7"}, T2["v7"])
    check("another chart's V7 token gives preview", r.headers.get("X-KV3-Access") == "preview")
    evs = [{**e, "certainty": "sure"} for e in EV]
    te2 = post("/api/report", {**R, "ver": "v7", "events": evs, "life": LQ}, T["v7"]).text
    check("v7 certainty is accepted and ±2 hours is described", "±2 hours" in te2 or "±2 घंटे" in te2 or "2 hours" in te2)
    cal = post("/api/v7/calendar", {**R, "ver": "v7"}, T["v7"])
    check("v7 calendar is ics and paid-only", cal.status_code == 200 and "BEGIN:VCALENDAR" in cal.text and "BEGIN:VEVENT" in cal.text, cal.text[:120])
    check("v7 calendar refused without unlock", post("/api/v7/calendar", {**R, "ver": "v7"}).status_code == 402)
    fb = post("/api/v7/feedback", {"report": {**R, "ver": "v7"}, "matches": [{"kind": "job", "year": 2014, "month": 8}]}, T["v7"])
    check("v7 feedback saved against the token", fb.status_code == 200 and fb.json().get("ok") is True and fb.json().get("stored") is True, str(fb.text)[:200])
    check("v7 feedback refused without unlock", post("/api/v7/feedback", {"report": {**R, "ver": "v7"}, "matches": []}).status_code == 402)
    rebuilt = post("/api/report", {**R, "ver": "v7", "events": evs, "life": LQ}, T["v7"]).text
    check("v7 rebuild sees stored ticks", 'data-kind="job"' in rebuilt and "checked" in rebuilt)
    check("report v6 is not built on the server", post("/api/report", {**R, "ver": "v6"}).status_code == 400)

    # V6: gated full text
    k0 = post("/api/v6/ticket", {**R, "ver": "v6"})
    check("v6 ticket: no token = 402", k0.status_code == 402)
    check("v6 ticket: V4+V5 token = 402", post("/api/v6/ticket", {**R, "ver": "v6"}, T["v45"]).status_code == 402)
    check("v6 ticket: V6 token for another chart = 402", post("/api/v6/ticket", {**R, "ver": "v6"}, T2["v6"]).status_code == 402)
    k1 = post("/api/v6/ticket", {**R, "ver": "v6"}, T["v6"])
    check("v6 ticket: V6 token = 200", k1.status_code == 200 and k1.json().get("k"))
    js = rq.get(base + "/api/v6/full.js", params={"k": k1.json()["k"]})
    check("full.js with ticket", js.status_code == 200 and "KV3G1" in js.text and "renderEnglish" in js.text and js.headers.get("cache-control", "").startswith("no-store"))
    check("full.js without ticket = 402", rq.get(base + "/api/v6/full.js").status_code == 402)
    pub = rq.get(base + "/v6/engine.js")
    check("public engine.js is the preview only, no 30-page claim", pub.status_code == 200 and "preview" in pub.text and "renderEnglish" not in pub.text and "30 pages" not in pub.text and "30 पृष्ठ" not in pub.text)
    r = post("/api/pdf", {**R, "ver": "v6"}, T["v6"]); check("v6 PDF is client print (501)", r.status_code == 501)
    r = post("/api/pdf", {**R, "ver": "v45"}); check("no token cannot fetch PDF", r.status_code in (402, 403))
    r = post("/api/pdf", {**R, "ver": "v3"}, T["v45"]); check("a V4+V5 token cannot fetch the V3 PDF", r.status_code in (402, 403), str(r.status_code))

    s_ = rq.Session(); H = {"origin": base}
    t_ = re.search(r'name="csrf" value="([^"]+)"', s_.get(base + "/admin").text)[1]
    check("admin login", s_.post(base + "/admin/login", data={"password": pw, "csrf": t_}, headers=H, allow_redirects=False).status_code == 303)
    page = s_.get(base + "/admin").text
    check("admin lists every version price", all(f"₹{WANT[p]//100}" in page for p in PRODS) and "V4+V5" in page and "V7" in page)
finally:
    srv.terminate()
print(f"\n{len(fails)} failed" if fails else "\nALL PASSED"); sys.exit(1 if fails else 0)
