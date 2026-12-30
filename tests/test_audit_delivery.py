"""Audit regressions for API responses, civil times, feedback and published builds."""
import io
import json
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from fastapi.testclient import TestClient
import app
import upi
from kundali.v7.extra import save_feedback, load_feedback, load_failed, _fb_key
from kundali.pdf_local import build_pdf

client = TestClient(app.app)
ny = dict(name="Sample", place="New York", date="2023-11-05", time="01:30",
          tz_name="America/New_York", lat=40.71, lon=-74)
for fields, reason in [({},"Repeated"), (dict(date="2023-03-12", time="02:30"),"did not exist"),
                       (dict(tz_name=None, country="US"),"time zone")]:
    r = client.post("/api/report", json={**ny, **fields})
    assert r.status_code == 422 and reason in r.json()["detail"]
early, late = [app.ReportReq(**ny, fold=i) for i in (0, 1)]
assert app._inp(early)["tz"] == -4 and app._inp(late)["tz"] == -5
assert app.pay.chart_hash(early) != app.pay.chart_hash(late)
assert app.pay.chart_hash(early) == app.pay.chart_hash(app.ReportReq(**ny))
assert app.pay.bind_hash_v1(early) == app.pay.bind_hash_v1(app.ReportReq(**ny))
# Existing purchases still open after the browser acquires more than eight.
from starlette.requests import Request
bought = [app.ReportReq(**dict(ny, lat=40.71+i/10), fold=0) for i in range(12)]
tokens = [app.pay.issue_unlock(app.pay.chart_hash(p), "demo", "v6")[0] for p in bought]
request = Request({"type":"http", "headers":[(b"x-unlock-token", ",".join(tokens).encode())]})
assert all(app._unlocked(request, p) for p in bought)
assert not app._unlocked(request, late)
assert not app._unlocked(request, early.model_copy(update={"ver":"v7"}))

r = client.post("/api/name_hi", json={"name":"Sample"})
assert r.status_code == 200 and "no-store" in r.headers["cache-control"]
assert client.get("/api/name_hi").status_code == 405
assert len({client.get(p).text.split("<title>")[1].split("</title>")[0]
            for p in ["/", "/lifebook", "/diary", "/report"]}) == 4
for v, slug in [("v6","report"),("v7","lifebook"),("v8","diary")]:
    assert 'rel="canonical" href="http://testserver/'+slug+'"' in client.get("/"+v).text
    with patch.object(app, "make_report", side_effect=AssertionError("full builder called for a preview")):
        preview = client.post("/api/report", json={**ny, "fold": 0, "ver": v})
        assert preview.status_code == 200 and preview.headers["x-kv3-access"] == "preview"
        assert ("no longer available" in preview.text if v == "v7" else all('id="'+key+'"' in preview.text for key in (("preview-guide","kv3lock") if v=="v6" else ("janma","glance","kv3lock"))))
        assert all('id="'+key+'"' not in preview.text for key in ("v7data","bhava","method","appendix"))
        assert "Checked by two independent calculations" not in preview.text

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    store = upi.LocalStore(tmp)
    match = [{"kind":"health", "year":2011}]
    with patch.object(upi, "store", return_value=store):
        assert save_feedback("token", "chart", match, failed=match)
        assert load_feedback("token", "chart") == load_failed("token", "chart") == match
        assert save_feedback("token", "chart", [])
        assert not store.list("kv3/v7fb2/")
        assert save_feedback("token", "chart", match)
        store.put(_fb_key("old"), json.dumps({"matches":match,"ts":0}), "application/json")
        assert not load_feedback("old","other")
        for entry in store.list("kv3/"):
            os.utime(entry["url"], (1,1))
        upi.cleanup(store)
        assert not store.list("kv3/")
    paths = []
    def printer(src, dest):
        paths.append(Path(src))
        assert paths[-1].exists()
        raise OSError("simulated printer error")
    with patch("kundali.pdf_local.print_pdf", printer):
        try:
            build_pdf({}, "en", None, None, root/"test.pdf", builder=lambda *args: ("<p>sample</p>", None))
        except OSError:
            pass
        assert paths and not paths[0].exists()
    # Do not inherit the checkout via PYTHONPATH. Import from the actual ZIP.
    with zipfile.ZipFile(io.BytesIO(client.get("/api/source").content)) as z:
        assert all("routes/"+mod+".py" in z.namelist() for mod in ("admin","payments","tools"))
        z.extractall(root/"fresh")
    subprocess.run([sys.executable,"-c","import app; assert app.health()['ok']"], cwd=root/"fresh",
                   env={k:v for k,v in os.environ.items() if k!="PYTHONPATH"}, check=True)
print("Civil times, name privacy, product metadata, previews, retention, PDF cleanup and source import passed")
