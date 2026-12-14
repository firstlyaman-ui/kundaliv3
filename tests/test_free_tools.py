"""Free tools page: daily Panchang, chart facts for the chat (no birth data in them), career finder, the page's security headers.
Run: python tests/test_free_tools.py"""
import os, sys, re, json, tempfile, secrets, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "vendor"))
os.environ["KV3_LOCAL_STORE"] = tempfile.mkdtemp(prefix="kv3t_"); os.environ["UNLOCK_TOKEN_SECRET"] = secrets.token_hex(16); os.environ["ADMIN_PASSWORD"] = secrets.token_hex(8)
for k in ("KV3_AI_URL", "KV3_AI_KEY", "KV3_AI_MODEL"): os.environ.pop(k, None)
from fastapi.testclient import TestClient
import app as A
from kundali import tools
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}"))
    if not cond: fails.append(name)
c = TestClient(A.app)

r = c.get("/tools")
csp = r.headers.get("content-security-policy", "")
check("tools page loads", r.status_code == 200 and "Ask your kundali" in r.text)
check("tools page allows only its own scripts", all(h in csp for h in re.findall(r"'sha256-[^']+'", A.CSP_TOOLS)) and "unsafe-eval" not in csp)
check("tools page may reach the free chat service and place search, nothing else", "https://text.pollinations.ai" in csp and "geocoding-api.open-meteo.com" in csp and "razorpay" not in csp)
check("the main page does not allow the chat service", "pollinations" not in A.CSP_APP)
check("home page links to the tools", 'href="/tools' in c.get("/").text)

# Panchang: rahu kaal, yamaganda and gulika fall in the right eighth of the day for every weekday
start = dt.date(2026, 12, 7)   # a Monday
def mins(s): h, m = s.split(":"); return int(h) * 60 + int(m)
for i in range(7):
    d = start + dt.timedelta(days=i)
    p = tools.day_panchang(d, 28.6139, 77.209, 5.5, "Delhi")
    sr, ss = mins(p["sunrise"]), mins(p["sunset"]); part = (ss - sr) / 8
    k = lambda x: round((mins(x["start"]) - sr) / part) + 1
    ok = (k(p["rahu_kaal"]), k(p["yamaganda"]), k(p["gulika"])) == (tools.RAHU[i], tools.YAMA[i], tools.GULI[i])
    check(f"{p['weekday'][1]}: rahu kaal, yamaganda, gulika in the right part of the day", ok)
    check(f"{p['weekday'][1]}: weekday matches the date", p["weekday"][1] == d.strftime("%A"))
    check(f"{p['weekday'][1]}: 16 choghadiya, first by the day lord", len(p["choghadiya"]) == 16 and p["choghadiya"][0]["name"][1] == ["Amrit", "Rog", "Labh", "Shubh", "Char", "Kaal", "Udveg"][i])
    if i == 2: check("no Abhijit muhurta on Wednesday", p["abhijit"] is None)
p = tools.day_panchang(dt.date(2026, 12, 11), 28.6139, 77.209, 5.5, "Delhi")
check("Delhi sunrise in December is about 7 am", 6 * 60 + 55 <= mins(p["sunrise"]) <= 7 * 60 + 12, p["sunrise"])
check("tithi and month read at sunrise", p["tithi"]["paksha"][1] == "Shukla" and p["tithi"]["n"] == 2 and p["month"]["amanta"][1] == "Margashirsha", str(p["tithi"]))
r = c.post("/api/panchang", json=dict(date="2026-06-21", place="Oslo", lat=59.91, lon=10.75, tz_name="Europe/Oslo"))
check("panchang works away from India with summer time", r.status_code == 200 and r.json()["sunrise"].startswith("03:"), r.text[:200])
check("panchang refuses the polar circles", c.post("/api/panchang", json=dict(date="2026-06-21", lat=70, lon=20)).status_code == 422)

# Facts: no birth data, sensible content, for several kinds of births
births = [dict(name="Aarav Sharma", gender="M", date="1990-05-17", time="10:30", place="Lucknow", lat=26.85, lon=80.95, tz_name="Asia/Kolkata"),
          dict(name="Meera Iyer", gender="F", date="1950-02-03", time="05:10", place="Mumbai", lat=19.07, lon=72.88, tz=5.5, clock="bombay"),
          dict(name="Ravi Kumar", gender="M", date="1943-08-15", time="23:50", place="Kolkata", lat=22.57, lon=88.36, tz_name="Asia/Kolkata"),
          dict(name="Kid Test", gender="F", date="2018-11-02", time="04:15", place="Pune", lat=18.52, lon=73.86, tz_name="Asia/Kolkata"),
          dict(name="Sam Lee", gender="M", date="1985-03-09", time="14:20", place="Sydney", lat=-33.87, lon=151.21, tz_name="Australia/Sydney")]
for b in births:
    r = c.post("/api/facts", json=b)
    if r.status_code != 200: check(f"{b['place']}: facts load", False, r.text[:200]); continue
    j = r.json(); s = json.dumps(j, ensure_ascii=False)
    y, mo, d = b["date"].split("-")
    check(f"{b['place']}: no name, date, time or place in the facts", b["name"].split()[0] not in s and b["date"] not in s and b["place"] not in s
          and b["time"] not in s and f"{d}-{mo}-{y}" not in s and f"{int(d)} " + dt.date(int(y), int(mo), int(d)).strftime('%b') not in s)
    f = j["facts"]
    check(f"{b['place']}: nine planets, twelve houses, a running period", len(f["planets"]) == 9 and len(f["houses"]) == 12 and f["dasha"] and f["dasha"]["md"])
    check(f"{b['place']}: chat prompt within the free service's limit", len(j["prompt"]) < 6000 and "Never predict death" in j["prompt"])
    check(f"{b['place']}: a short answer for every topic", all(k in j["answers"] for k in ("career", "marriage", "money", "health", "timing", "nature")))
    check(f"{b['place']}: career finder names up to three planets with reasons", 1 <= len(f["career"]) <= 3 and all(x["why"] for x in f["career"]))
    if b["name"] == "Kid Test": check("a child's chart is marked as a child", f["child"] and "This is a child" in j["prompt"])
check("the paid-service chat is off unless the server is set up for it", c.post("/api/ask", json=dict(births[0], question="hi")).status_code == 404)
print("\n" + ("ALL PASSED" if not fails else "FAILED: " + ", ".join(fails))); sys.exit(1 if fails else 0)
