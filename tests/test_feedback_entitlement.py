"""Synthetic security regression: do not share optional V7 feedback across paid entitlements."""
import json, os, sys, tempfile, time
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
from starlette.requests import Request
import app, pay, upi
from kundali.v7.extra import _fb_key, _fb_key2, _fb_entitlement_key, save_feedback, load_feedback, load_failed

birth = dict(name="Synthetic Sample", place="Delhi", date="2000-01-01", time="12:00",
             tz_name="Asia/Kolkata", lat=28.6139, lon=77.209, gender="M", ver="v7")
A = [{"kind":"health","year":2011,"month":3}]
B = [{"kind":"job","year":2019,"month":4}]

def req(token):
    return Request({"type":"http","headers":[(b"x-unlock-token",token.encode())]})

with patch.dict(os.environ, {"UNLOCK_TOKEN_SECRET":"synthetic-test-secret-not-production"}):
    r=app.ReportReq(**birth)
    bh=pay.bind_hash(r)
    a=pay.issue_unlock(bh,"paid_entitlement_A","v7")[0]
    b=pay.issue_unlock(bh,"paid_entitlement_B","v7")[0]
    free=pay.issue_unlock(bh,"free_same_coupon_chart","v7")[0]
    v6=pay.issue_unlock(bh,"paid_entitlement_A","v6")[0]
    reissue=pay._sign({"h":bh,"exp":int(time.time())+1000,"pid":"paid_entitlement_A","v":"v7"}, "unlock")
    body,mac=a.split(".");tampered=body+"."+("A" if mac[0]!="A" else "B")+mac[1:]
    other=app.ReportReq(**dict(birth,lat=29))
    assert app._feedback_entitlement(req(a),r)=="paid_entitlement_A"
    assert app._feedback_entitlement(req(b),r)=="paid_entitlement_B"
    assert app._feedback_entitlement(req(reissue),r)=="paid_entitlement_A"
    assert app._feedback_entitlement(req(free),r) is None
    assert app._feedback_entitlement(req(v6),r) is None
    assert app._feedback_entitlement(req(tampered),r) is None
    assert app._feedback_entitlement(req(a),other) is None
    assert app._unlocked(req(free),r)  # free unlock still valid
    with tempfile.TemporaryDirectory() as tmp:
        st=upi.LocalStore(tmp)
        with patch.object(upi,"store",return_value=st):
            client=TestClient(app.app)
            def submit(token, matches, failed=[]):
                return client.post("/api/v7/feedback",json={"report":birth,"matches":matches,"failed":failed},headers={"X-Unlock-Token":token})
            assert submit(a,A,A).json()["stored"]
            assert load_feedback("paid_entitlement_A",bh)==A
            assert load_failed("paid_entitlement_A",bh)==A
            assert not load_feedback("paid_entitlement_B",bh)
            assert submit(b,B).json()["stored"]
            assert load_feedback("paid_entitlement_B",bh)==B
            assert load_feedback("paid_entitlement_A",bh)==A
            assert submit(reissue,A).json()["stored"]
            assert not _fb_entitlement_key("free_same_coupon_chart",bh)
            no_store=submit(free,B)
            assert no_store.status_code==200 and no_store.json()["stored"] is False
            assert submit(v6,B).status_code==402
            assert submit(tampered,B).status_code==402
            legacy=json.dumps({"h":bh,"matches":B,"ts":int(time.time())})
            st.put(_fb_key2(bh),legacy,"application/json")
            st.put(_fb_key(a),legacy,"application/json")
            assert not load_feedback("unknown",bh)
            assert submit(a,[]).json()["stored"]
            assert not load_feedback("paid_entitlement_A",bh)
            assert load_feedback("paid_entitlement_B",bh)==B
            assert st.get(_fb_key2(bh)) and st.get(_fb_key(a))
            assert all("paid_entitlement" not in item["pathname"] and a not in item["pathname"] for item in st.list("kv3/v7fb2/entitlement/"))
print("PASS verified V7 entitlement isolation, same-entitlement reissue, free local-only feedback, denied invalid/non-V7 tokens, and legacy preservation")
