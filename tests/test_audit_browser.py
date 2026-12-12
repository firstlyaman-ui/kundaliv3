"""Exercise the actual HTTP responses and CSP. External services are fixtures."""
import os
import sys
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
for name in ("KV3_AI_URL", "KV3_AI_KEY", "KV3_AI_MODEL", "BLOB_READ_WRITE_TOKEN"):
    os.environ.pop(name, None)
import app
from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright

client = TestClient(app.app)
origin = "https://testserver"
reports, shared, errors, names = [], [], [], []
london = {"name":"London", "country":"United Kingdom", "latitude":51.51,
          "longitude":-0.12, "timezone":"Europe/London", "id":1}


def intercept(route):
    req = route.request
    path = urlsplit(req.url).path
    if req.url.startswith("https://geocoding-api.open-meteo.com/"):
        return route.fulfill(json={"results":[london]})
    if req.url.startswith("https://text.pollinations.ai/"):
        shared.append(req.post_data_json)
        return route.fulfill(json={"choices":[{"message":{"content":"Sample reply"}}]},
                             headers={"Access-Control-Allow-Origin":origin})
    if not req.url.startswith(origin+"/"):
        return route.abort()
    if path == "/api/name_hi":
        names.append(req)
    if path == "/api/report":
        reports.append(req.post_data_json)
        return route.fulfill(content_type="text/html", body="<html><body>Sample</body></html>")
    res = client.request(req.method, req.url, content=req.post_data_buffer,
                         headers={"content-type":req.headers.get("content-type","")})
    route.fulfill(status=res.status_code, body=res.content, headers=dict(res.headers))


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width":390,"height":844}, reduced_motion="reduce")
    page.set_default_timeout(15000)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route("**/*", intercept)
    page.goto(origin)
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
    for group, value in (("lang2", "hi"), ("ver2", "v6"), ("ver2", "v7")):
        with page.expect_response(origin+"/api/report"):
            page.locator(f'[data-seg="{group}"] button[data-v="{value}"]').click()
        page.wait_for_selector("#load:not(.on)", state="attached")
        assert reports[-1]["lang"] == "hi"
        for key in ("life","events","v7_calc"):
            if value == "v6":
                assert key not in reports[-1]
            else:
                assert reports[-1][key] == stored[key]
    page.goto(origin+"/tools#pan")
    page.fill("#pplace","London")
    page.click("#pgo")
    assert "suggestions" in page.inner_text("#perr")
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
    assert not errors, errors
    browser.close()
print("Partner switch, location changes, name POST, saved options and AI sharing verified")
