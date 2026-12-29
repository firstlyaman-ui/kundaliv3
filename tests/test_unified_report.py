"""New edition must preserve unlock/chart boundaries and share one exact timeline.
Synthetic reports only; no external calls or production payments."""
import os,sys,tempfile,secrets
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ["KV3_LOCAL_STORE"]=tempfile.mkdtemp(prefix="kv3-unified-")
os.environ["UNLOCK_TOKEN_SECRET"]=secrets.token_hex(32)
os.environ["ADMIN_PASSWORD"]=secrets.token_hex(16)
os.environ.pop("BLOB_READ_WRITE_TOKEN",None)
from fastapi.testclient import TestClient
from unittest.mock import patch
from datetime import datetime, timezone,timedelta
from kundali.snapshot import Snapshot
import app
c=TestClient(app.app)
r=dict(name="Synthetic Example",date="1990-01-01",time="12:00:00",place="New Delhi",lat=28.6139,lon=77.209,tz=5.5,gender="M",ver="v6",time_sure=True,
       v7_calc=dict(ayanamsa="lahiri",node="mean",year="sidereal"))
header={"X-KV3-Edition":"unified","X-KV3-As-Of":"2026-12-29T18:00:00+00:00","X-KV3-Chart-Data":"1"}
token,_=app.pay.issue_unlock(app.pay.bind_hash(app.ReportReq(**r)),"demo","v6")
# Never generate or transmit paid interpretations in preview.
with patch("kundali.unified.interpretation.topic_readings",side_effect=AssertionError("paid builder invoked in preview")):
    preview=c.post("/api/report",json=r,headers=header)
    assert preview.status_code==200 and preview.headers["X-KV3-Access"]=="preview"
    assert 'data-edition="unified"' in preview.text and 'id="kv3lock"' in preview.text
    assert all('id="'+k+'"' not in preview.text for k in ("reading","positions","timing","year","yogas","appendix","topic-1"))
    assert "₹599" in preview.text and "no-store" in preview.headers["cache-control"]
    assert "X-KV3-Snapshot" not in preview.headers
assert c.post("/api/pdf",json=r,headers=header).status_code==402
assert c.post("/api/v7/calendar",json=r,headers=header).status_code==402
# Forged and another chart tokens do not grant access to the new edition.
for bad in ["bad."+secrets.token_hex(16),token]:
    q=r if bad!=token else dict(r,time="12:01:00")
    rr=c.post("/api/report",json=q,headers={**header,"X-Unlock-Token":bad})
    assert rr.status_code==200 and rr.headers["X-KV3-Access"]=="preview"
# Same computed chart and exact period boundaries in all four languages.
doc=None
for lang in ("en","hi","hl","bi"):
    rr=c.post("/api/report",json=dict(r,lang=lang),headers={**header,"X-Unlock-Token":token})
    assert rr.status_code==200,rr.text[:250]
    assert rr.headers["X-KV3-Access"]=="full"
    j=rr.json()
    assert 'data-edition="unified"' in j["html"] and 'id="kv3lock"' not in j["html"]
    assert all('id="'+k+'"' in j["html"] for k in ("reading","positions","timing","year","yogas","appendix"))
    assert len(j["html"].split('class="topic"'))==9
    assert "Source Sans" not in j["html"]
    snap=Snapshot.model_validate(j["snapshot"])
    if doc is None:doc=snap
    else:assert doc==snap
    assert rr.headers["X-KV3-Snapshot"]==doc.snapshot_id
    assert snap.chart.natal.lagna.sign=="Pisces"
    assert snap.chart.natal.nakshatra=="Dhanishta"
period=doc.chart.period_at(datetime.fromisoformat(header["X-KV3-As-Of"]))
assert period.mahadasha and period.antardasha
# Existing token for another product stays version-bound. The old product's
# valid token can explicitly reopen the fresh layout without any price change.
for sku in ("v7","v8"):
    req=dict(r,ver=sku)
    rr=c.post("/api/report",json=req,headers={**header,"X-Unlock-Token":token})
    assert rr.headers["X-KV3-Access"]=="preview"
    old,_=app.pay.issue_unlock(app.pay.bind_hash(app.ReportReq(**req)),"demo",sku)
    rr=c.post("/api/report",json=req,headers={**header,"X-Unlock-Token":old})
    assert rr.headers["X-KV3-Access"]=="full" and rr.json()["snapshot"]==doc.model_dump(mode="json")
# Old signed v1 exact content remains supported; no edition field is included in
# model or chart hash and explicit legacy API retains the old generation contract.
v1,_=app.pay.issue_unlock(app.pay.bind_hash_v1(app.ReportReq(**r)),"demo","v6")
rr=c.post("/api/report",json=r,headers={**header,"X-Unlock-Token":v1})
assert rr.headers["X-KV3-Access"]=="full"
legacy=c.post("/api/report",json=r,headers={"X-Unlock-Token":token})
assert legacy.status_code==200 and 'data-edition="unified"' not in legacy.text
# Calendar must match exact computed antardasha start; no event predictions.
cal=c.post("/api/v7/calendar",json=r,headers={**header,"X-Unlock-Token":token,"X-KV3-Snapshot":doc.snapshot_id})
assert cal.status_code==200 and "VEVENT" in cal.text and "DTSTART:" in cal.text
for line in cal.text.splitlines():
    if line.startswith("DTSTART:"):
        t=datetime.strptime(line[8:],"%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
        assert any(abs((p.start-t).total_seconds())<1 for p in doc.chart.periods)
assert "not an event prediction" in cal.text.lower()
# Discard questionnaires in new report. Reuse the same signed input, but make
# optional biography inconsistent; its visible chart and content remain identical.
with_bio=dict(r,events=[dict(kind="job",year=2014)],life=dict(job="retired"))
rr=c.post("/api/report",json=with_bio,headers={**header,"X-Unlock-Token":token})
assert rr.status_code==200 and rr.json()["snapshot"]==doc.model_dump(mode="json")
# Unverified time / child: adult questions and fine divisional data withheld.
child=dict(r,date="2022-01-01",time_sure=False)
childtok,_=app.pay.issue_unlock(app.pay.bind_hash(app.ReportReq(**child)),"demo","v6")
rr=c.post("/api/report",json=child,headers={**header,"X-Unlock-Token":childtok})
assert rr.status_code==200
h=rr.json()["html"]
assert len(h.split('class="topic"'))==5
assert "Optional Ashtakoota comparison" not in h and "Manglik check" not in h
assert "D9 and finer chart diagrams are withheld" in h
assert c.get("/api/pay/config").json()["prices"]=={"v6":"599","v7":"699","v8":"499"}
print("PASS: unified paywall, 4 locales and exact snapshots, legacy SKU/token compatibility, timing calendar, biography exclusion, child safety and unchanged prices")
