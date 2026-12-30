"""Exercise the actual HTTP responses and CSP. External services are fixtures."""
import os
import sys
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
for name in ("KV3_AI_URL", "KV3_AI_KEY", "KV3_AI_MODEL", "BLOB_READ_WRITE_TOKEN"):
    os.environ.pop(name, None)
import app
from kundali.snapshot import Snapshot
from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright

client = TestClient(app.app)
origin = "https://testserver"
reports, shared, errors, names, facts_requests = [], [], [], [], []
real_reports = False
london = {"name":"London", "country":"United Kingdom", "latitude":51.51,
          "longitude":-0.12, "timezone":"Europe/London", "id":1}


delhi = {"name":"Delhi", "country":"India", "latitude":28.6139,
         "longitude":77.209, "timezone":"Asia/Kolkata","id":2}
quick_requests = []


def intercept(route):
    req = route.request
    path = urlsplit(req.url).path
    if req.url.startswith("https://geocoding-api.open-meteo.com/"):
        return route.fulfill(json={"results":[delhi if "Delhi" in req.url else london]})
    if req.url.startswith("https://text.pollinations.ai/"):
        shared.append(req.post_data_json)
        return route.fulfill(json={"choices":[{"message":{"content":"Sample reply"}}]},
                             headers={"Access-Control-Allow-Origin":origin})
    if not req.url.startswith(origin+"/"):
        return route.abort()
    if path == "/api/name_hi":
        names.append(req)
    if path.startswith("/api/birth-tools/"):
        quick_requests.append(req.post_data_json)
    if path == "/api/facts":
        facts_requests.append(req)
    if path == "/api/report" and not real_reports:
        reports.append(req.post_data_json)
        return route.fulfill(content_type="text/html", body="<html><body>Sample</body></html>")
    res = client.request(req.method, req.url, content=req.post_data_buffer,
                         headers={k:v for k,v in req.headers.items() if k.startswith("x-") or k=="content-type"})
    route.fulfill(status=res.status_code, body=res.content, headers=dict(res.headers))


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width":390,"height":844}, reduced_motion="reduce")
    page.set_default_timeout(15000)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route("**/*", intercept)
    page.goto(origin)
    assert page.locator("#sheet").evaluate("e=>e.inert") and page.locator("#pay").evaluate("e=>e.inert")
    assert page.locator("#sheet").get_attribute("aria-hidden") == "true"
    assert page.locator("#pay").get_attribute("aria-hidden") == "true"
    page.click("#go")
    assert page.locator("#name").evaluate("e=>e===document.activeElement")
    assert page.locator("#name").get_attribute("aria-invalid") == "true"
    assert not page.get_by_role("textbox", name="Partner's name").count()
    assert page.locator("#p_name").is_disabled()
    page.click("#ptog")
    assert page.get_by_role("textbox", name="Partner's name").count() == 1
    page.click("#ptog")
    assert not page.get_by_role("textbox", name="Partner's name").count()
    page.fill("#name","Sample")
    page.fill("#date","2000-01-01")
    page.fill("#time","17:30")
    page.click("#man0")
    page.fill("#lat","28.6139")
    page.fill("#lon","77.209")
    page.fill("#place","London")
    page.click("#sug button")
    assert page.locator("#manual").is_hidden()
    page.click("#go")
    page.wait_for_selector("#sheet.on")
    assert not page.locator("#sheet").evaluate("e=>e.inert")
    assert page.locator("#main").evaluate("e=>e.inert")
    assert page.locator("#pdf").get_attribute("aria-label") == "Download or print PDF"
    page.click("#findbtn")
    page.wait_for_selector("#findbar", state="visible")
    stool, findbar, frame = [page.locator(sel).bounding_box() for sel in (".stool", "#findbar", ".frame")]
    assert stool and findbar and frame
    assert findbar["y"] >= stool["y"] + stool["height"] - 1
    assert frame["y"] >= findbar["y"] + findbar["height"] - 1
    page.press("#findq","Escape")
    assert page.locator("#findbar").is_hidden() and page.locator("#sheet").get_attribute("aria-hidden") == "false"
    page.click("#close")
    assert page.locator("#sheet").evaluate("e=>e.inert")
    assert not page.locator("#main").evaluate("e=>e.inert")
    assert names and all(r.method=="POST" and "?" not in r.url for r in names)
    assert reports[0]["tz_name"] == "Europe/London" and reports[0]["lat"] == 51.51
    assert reports[0]["lon"] == -0.12 and "partner" not in reports[0]
    stored = dict(reports[0], v7_calc={"ayanamsa":"raman","node":"true","year":"360"},
                  events=[{"kind":"move","year":2022}], life={"job":"retired"})
    page.evaluate("""b=>localStorage.setItem('kv3_paid',JSON.stringify([
        {k:'sample',label:'Sample',ver:'v7',lang:'en',b}]))""", stored)
    page.reload()
    page.click("#unlockslist button")
    page.wait_for_selector("#sheet.on")
    for key in ("life","events","v7_calc"):
        assert reports[-1][key] == stored[key]
    for group, value in (("lang2", "hi"), ("ver2", "v6")):
        with page.expect_response(origin+"/api/report"):
            page.locator(f'[data-seg="{group}"] button[data-v="{value}"]').click()
        page.wait_for_selector("#load:not(.on)", state="attached")
        assert reports[-1]["lang"] == "hi"
        for key in ("life","events","v7_calc"):
            if value == "v6":
                assert key not in reports[-1]
            else:
                assert reports[-1][key] == stored[key]
    page.click("#close")
    page.click("#unlockslist button")
    page.wait_for_selector("#sheet.on")
    for key in ("life","events","v7_calc"):
        assert reports[-1][key] == stored[key]
    page.goto(origin+"/tools#pan")
    page.fill("#pplace","London")
    page.click("#pgo")
    assert "suggestions" in page.inner_text("#perr")
    page.fill("#pplace","")
    page.click("#pgo")
    assert "suggestions" in page.inner_text("#perr")  # no silent fallback after edit
    page.press("#t-pan","ArrowRight")
    assert page.locator("#t-ask").get_attribute("aria-selected") == "true"
    assert page.locator("#t-ask").evaluate("e=>e===document.activeElement")
    page.fill("#nm","Sample")
    page.fill("#bd","2000-01-01")
    page.fill("#bt","17:30")
    page.fill("#bp","London")
    page.click("#bsug button")
    page.click("#read")
    page.wait_for_selector("#whoout:not([hidden])")
    assert "six recent messages" in page.inner_text("#asknote")
    page.fill("#q","Which houses?")
    page.press("#q","Enter")
    assert page.locator("#aiConsent").evaluate("e=>e===document.activeElement")
    assert not shared
    page.check("#aiConsent")
    page.click("#send")
    page.get_by_text("Sample reply").wait_for()
    assert len(shared)==1 and shared[0]["messages"][-1]["content"]=="Which houses?"
    page.fill("#bt","17:31")
    assert page.locator("#whoout").is_hidden()
    assert page.locator("#send").is_disabled()
    assert page.locator("#aiConsent").is_disabled() and not page.locator("#aiConsent").is_checked()
    assert page.locator("#dl").is_disabled() and page.locator("#share").is_disabled()
    assert len(shared)==1
    # Opt-in JSON response from a real unlocked report, then the actual one-time Ask handoff.
    real_reports = True
    body = dict(name="Site Check", date="2000-01-01", time="16:18:25", place="Delhi",
                lat=28.6139, lon=77.209, tz_name="Asia/Kolkata", ver="v7", time_sure=True,
                v7_calc=dict(ayanamsa="lahiri", node="mean", year="sidereal"))
    tok, expiry = app.pay.issue_unlock(app.pay.bind_hash(app.ReportReq(**body)), "demo", "v7")
    page.evaluate("""([b,t,exp])=>{
        localStorage.setItem('kv3_unlocks',JSON.stringify([{t,exp}]));
        localStorage.setItem('kv3_paid',JSON.stringify([{k:'test',label:'Site Check',ver:'v7',lang:'en',b}]))
    }""", [body,tok,expiry])
    page.goto(origin)
    page.click("#unlockslist button")
    page.wait_for_selector("#chartData",timeout=45000)
    page.click("#chartData")
    assert "one arcminute" in page.inner_text("#chartDetails")
    with page.expect_download() as transfer:
        page.click("#chartSave")
    doc = Snapshot.model_validate_json(transfer.value.path().read_bytes(),strict=True)
    assert doc.chart.natal.lagna.sign == "Gemini"
    assert doc.snapshot_id[:12] in page.inner_text("#chartDetails")
    page.press("#chartSave","Escape")
    assert page.locator("#sheet.on").count() and not page.locator("#chartPanel").is_visible()
    page.click("#chartData")
    previous = len(facts_requests)
    page.click("#chartAsk")
    page.wait_for_url(origin+"/tools#ask")
    page.wait_for_selector("#whoout:not([hidden])")
    assert doc.snapshot_id[:12] in page.inner_text("#whoout")
    assert "D9 Libra" in page.inner_text("#whoout")
    assert not page.is_checked("#aiConsent") and len(facts_requests)==previous and len(shared)==1
    assert not page.evaluate("sessionStorage.getItem('kv3_ask_chart_v1')")
    assert not page.evaluate("JSON.stringify(localStorage).includes('birth_utc')")
    page.goto(origin+"/tools#names")
    assert page.is_hidden("#nm") and page.is_hidden("#gd")
    page.fill("#quickDate","2000-01-01")
    page.fill("#quickTime","16:20:00")
    page.fill("#quickPlace","Delhi")
    page.wait_for_selector("#quickSug button")
    page.press("#quickPlace","ArrowDown")
    page.wait_for_timeout(250)
    # The accessible combobox keeps DOM focus on the input and moves active option
    # via aria-activedescendant, instead of adding each suggestion to the Tab order.
    assert page.locator("#quickPlace").evaluate("e=>e===document.activeElement")
    active = page.locator("#quickPlace").get_attribute("aria-activedescendant")
    assert active
    option = page.locator("#"+active)
    assert option.is_visible() and option.get_attribute("role") == "option"
    assert option.get_attribute("aria-selected") == "true"
    page.keyboard.press("Enter")
    assert page.locator("#quickPlace").evaluate("e=>e._pl && e._pl.name==='Delhi'")
    page.click("#quickGo")
    page.locator("#quickResult").get_by_text("Tara",exact=True).wait_for()
    expected = page.inner_text("#quickResult")
    assert "Swati" in expected and "Tarak" in expected
    page.click("#quickGo")
    page.locator("#quickResult").get_by_text("Tara",exact=True).wait_for()
    assert page.inner_text("#quickResult") == expected
    page.click("#t-gems")
    assert not page.inner_text("#quickResult")
    page.click("#quickGo")
    page.locator("#quickResult").get_by_text("Emerald",exact=True).wait_for()
    assert page.locator("#quickResult a").count()==4
    page.click("#lang")
    assert "पन्ना" in page.inner_text("#quickResult")
    page.fill("#quickTime","16:16:00")
    assert not page.inner_text("#quickResult")
    page.click("#quickGo")
    page.locator("#quickResult").get_by_text("हीरा",exact=True).wait_for()
    assert len(quick_requests)==4 and len(shared)==1
    assert all(set(q)=={"date","time","lat","lon","tz_name"} for q in quick_requests)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    browser.close()
print("Partner switch, location changes, name POST, saved options and AI sharing verified")
