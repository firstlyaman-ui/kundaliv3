"""Check the fixed name catalogue, the source gate and the public birth endpoints."""
import concurrent.futures
from pathlib import Path
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT/"vendor")]
import app
from fastapi.testclient import TestClient
from kundali import birth_tools as guide
from kundali.engine import Chart, NAK, SIGNS, LORD
EXPECTED_STONES = {"Sun":"Ruby","Moon":"Pearl","Mars":"Red coral","Mercury":"Emerald","Jupiter":"Yellow sapphire","Venus":"Diamond","Saturn":"Blue sapphire"}

c = Chart("Sample", (2000,1,1,16,20,0), 5.5, 28.6139, 77.209, "Delhi")
for idx in range(108):
    c.pos["Moon"] = (idx+.5)*360/108
    fact = c.avakahada()
    sound = guide.baby_names(NAK[idx//4], idx%4+1)
    assert sound["syllable"] == fact["syllable"]
    start = sound["alternative"] or sound["syllable"]
    assert all(n["hi"].startswith(start) for n in sound["names"])
    assert len({n["en"] for n in sound["names"]}) == 2
for i, sign in enumerate(SIGNS):
    result = guide.gemstone(sign, 30*i+15)
    assert result["ruler"] == LORD[i]
    assert result["stone"].casefold() == EXPECTED_STONES[LORD[i]].casefold()
    assert len({s["publisher"] for s in result["sources"]}) == 4
assert guide.gemstone("Gemini",60.002)["near_boundary"]
refs = guide._SIGN_SOURCES
with patch.object(guide, "_SIGN_SOURCES", refs[:1]):
    assert guide.gemstone("Aries",5)["stone"] is None
with patch.object(guide, "_SIGN_SOURCES", (refs[0],refs[0],refs[0])):
    assert guide.gemstone("Gemini",61)["stone"] is None
with patch.object(guide, "_SIGN_SOURCES", tuple((str(i), "https://example.com", refs[0][2]) for i in range(7))):
    assert guide.gemstone("Aries",5)["stone"] is None
with patch.object(guide, "_SIGN_SOURCES", refs[:2]):
    assert guide.gemstone("Leo",125)["stone"] == "Ruby"
with patch.object(guide, "_SIGN_SOURCES", refs[:2]+(("Different", "https://example.com", ("Ruby",)),)):
    assert guide.gemstone("Aries",5)["stone"] is None

client = TestClient(app.app)
case = dict(date="2000-01-01",time="16:20",lat=28.6139,lon=77.209,tz_name="Asia/Kolkata")
def response(tool, payload=case, status=200):
    r = client.post("/api/birth-tools/"+tool,json=payload)
    assert r.status_code == status, r.text
    if status==200:
        assert "no-store" in r.headers["cache-control"]
        assert not any(x in r.text for x in ["2000-01-01","16:20","28.6139","Delhi","Kolkata","77.209","signature"])
    return r.content

with patch("urllib.request.urlopen",side_effect=AssertionError("external service used")):
    for mode in ["names","gems"]:
        original = response(mode)
        assert original == response(mode,dict(case,time="16:20:00",tz=5.5))
        assert original == response(mode,dict(case,name="Another",gender="F",place="Delhi"))
        assert (b'Tara' if mode=="names" else b'Emerald') in original
        response(mode,dict(case,date="2100-01-01"),422)
        response(mode,dict(case,time="24:00"),422)
        ny = dict(date="1995-10-29",time="01:30",lat=40.71,lon=-74,tz_name="America/New_York")
        response(mode,ny,422)
        if mode=="names":
            assert response(mode,dict(ny,fold=0)) != response(mode,dict(ny,fold=1))
    response("unknown",case,404)
    cusp = dict(case,time="16:16")
    other = dict(cusp,v7_calc=dict(ayanamsa="raman",node="true",year="360"))
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        replies = list(pool.map(lambda body: response("gems",body), [cusp,other]*3))
    assert len(set(replies[::2])) == len(set(replies[1::2])) == 1
    assert b"Diamond" in replies[0] and b"Emerald" in replies[1]
print("PASS 108 padas, 12 sign lords, source agreement, input privacy, offsets and deterministic replay")
