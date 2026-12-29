"""Only fictional requests; no external payment or chart provider calls."""
import os, sys, secrets, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.pop("VERCEL", None)
os.environ.pop("BLOB_READ_WRITE_TOKEN", None)
os.environ["KV3_LOCAL_STORE"] = tempfile.mkdtemp()
os.environ["UNLOCK_TOKEN_SECRET"] = secrets.token_hex(16)
import app, pay
from pydantic import ValidationError
from fastapi.testclient import TestClient
base = dict(name="Synthetic", gender="M", date="1990-01-01", time="12:00",
            lat=28.61, lon=77.20, country="India", tz_name="Asia/Kolkata")
def request(**kwargs): return app.ReportReq(**(base | kwargs))
def refusal(**kwargs):
    try: request(**kwargs)
    except ValidationError: return
    raise AssertionError("invalid dual time zone accepted")
named = request()
both = request(tz=5.5)
assert pay.bind_hash(named) == pay.bind_hash(both)
assert app._inp(named)["tz"] == app._inp(both)["tz"] == 5.5
tok, _ = pay.issue_unlock(pay.bind_hash(named), "synthetic_pid")
assert pay.check_unlock(tok, pay.bind_keys(both))
assert pay.check_unlock(tok, pay.bind_keys(named))
assert app._inp(request(tz_name=None, tz=5.5))["tz"] == 5.5
refusal(tz=0)
refusal(tz=5.5, tz_name="Invalid/Zone")
dst = dict(date="2021-11-07", time="01:30", tz_name="America/New_York", country="USA")
refusal(**dst, tz=-4)
refusal(**dst, tz=-4, fold=1)
assert app._inp(request(**dst, tz=-4, fold=0))["tz"] == -4
assert app._inp(request(**dst, tz=-5, fold=1))["tz"] == -5
refusal(date="2021-03-14", time="02:30", tz_name="America/New_York", tz=-5)
assert app._inp(request(date="1940-01-01", clock="bombay"))["tz"] == 4 + 51/60
assert app._inp(request(date="1940-01-01", tz=5.5, clock="calcutta"))["tz"] == 5+53/60+20/3600
# Validation is shared by report and payment models, including partner.
c=TestClient(app.app)
invalid = dict(base, tz=0)
for path, body in [
    ("/api/report", invalid),
    ("/api/pay/order", invalid),
    ("/api/upi/quote", {"report": invalid}),
    ("/api/coupon/free", {"report": invalid, "coupon": "SYNTHETIC"}),
    ("/api/report", dict(base, partner=invalid))]:
    r=c.post(path,json=body)
    assert r.status_code == 422, (path,r.status_code)
    assert "Synthetic" not in r.text
os.environ["SITE_URL"]="https://kundali.kedialabs.com"
r=c.get("/tools")
assert r.status_code==200 and '<link rel="canonical" href="https://kundali.kedialabs.com/tools">' in r.text
assert '<meta property="og:url" content="https://kundali.kedialabs.com/tools">' in r.text
assert r.headers["content-security-policy"] == app.CSP_TOOLS
print("PASS dual timezone compatibility, DST, legacy clock, nested payment validation and tools metadata")
