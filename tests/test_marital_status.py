"""Optional life context; actual chart and entitlement identity remain independent.
No network calls, provider payments or customer data. Run: python tests/test_marital_status.py.
"""
import os, sys, tempfile, secrets, datetime as dt
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.pop("BLOB_READ_WRITE_TOKEN", None)
os.environ.pop("VERCEL_ENV", None)
os.environ["KV3_LOCAL_STORE"] = tempfile.mkdtemp(prefix="kv3_marital_")
os.environ["UNLOCK_TOKEN_SECRET"] = secrets.token_hex(24)
os.environ["PAYMENT_MODE"] = "demo"
import app, pay
from fastapi.testclient import TestClient

base = dict(name="Example Person", gender="F", date="1994-07-14", time="10:20",
            place="Lucknow", lat=26.8467, lon=80.9462, tz_name="Asia/Kolkata",
            lang="en", ver="v6")
keys = ("unspecified", "unmarried", "married", "separated", "divorced", "widowed")
original = app.ReportReq(**base)
assert original.marital_status == "unspecified"
legacy_hash = pay.bind_hash_v1(original)
for product in ("v6", "v7", "v8"):
    source=app.ReportReq(**{**base,"ver":product})
    current=pay.bind_hash(source); old=pay.bind_hash_v1(source)
    for status in keys:
        req=app.ReportReq(**{**base,"ver":product,"marital_status":status})
        assert current == pay.bind_hash(req) and old == pay.bind_hash_v1(req)
        token,_=pay.issue_unlock(current,"synthetic-paid",product)
        assert pay.check_unlock(token,pay.bind_keys(req),product)
assert legacy_hash == pay.bind_hash_v1(original.model_copy(update={"marital_status":"divorced"}))
print("PASS all statuses preserve old/current entitlement identity in all three products", flush=True)

c = TestClient(app.app)
captured=[]
snapshots=set()
def preview(which, inp, L, now, comp):
    captured.append((which, inp["marital_status"], comp[3].marital_status, comp[3].child, "partner" in inp))
    if not comp[3].child:
        from kundali.snapshot import from_facts
        snapshots.add(from_facts(comp[3],inp).snapshot_id)
    return "<html><head></head><body><p>Example</p></body></html>"
with patch.object(app,"make_preview",side_effect=preview):
    for product,status in (("v6",None),("v6","unmarried"),("v8","married"),("v8","separated"),("v6","divorced"),("v8","widowed")):
        body={**base,"ver":product,**({"marital_status":status} if status else {})}
        res=c.post("/api/report",json=body)
        assert res.status_code==200,(res.status_code,res.text[:150])
        assert captured[-1][1:4]==(status or "unspecified",status or "unspecified",False)
    for product in ("v6","v8"):
        child={**base,"ver":product,"date":f"{dt.date.today().year-7}-01-15","marital_status":"married",
               "partner":{**base,"name":"Example Partner"}}
        res=c.post("/api/report",json=child)
        assert res.status_code==200,(res.status_code,res.text[:150])
        assert captured[-1][1:] == ("unspecified","unspecified",True,False)
assert len(snapshots)==1,"Personal context must not affect the astronomical snapshot ID"
assert c.post("/api/report",json={**base,"marital_status":"not-real"}).status_code==422
print("PASS actual HTTP build propagates allowed status to both reports; children neutralized and invalid input rejected",flush=True)

# Explicit historical V7 questionnaire is neutralized for a child, even when the new input is supplied.
child_req=app.ReportReq(**{**base,"date":f"{dt.date.today().year-7}-01-15","ver":"v7","marital_status":"married","life":{"marital":"married","children":3}})
inp,L,now,comp=app._build(child_req)
assert inp["marital_status"]=="unspecified" and "marital" not in inp["life"] and "children" not in inp["life"]
print("PASS historical questionnaire minor normalization",flush=True)
