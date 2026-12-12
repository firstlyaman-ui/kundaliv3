"""Identity, consented Ask, clock conventions, rectification, portable file and download checks."""
import datetime as dt
import json
import os
from pathlib import Path
import secrets
import sys
import tempfile
from unittest.mock import patch, MagicMock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "vendor")]
work = tempfile.TemporaryDirectory()
os.environ.update(KV3_LOCAL_STORE=work.name, UNLOCK_TOKEN_SECRET=secrets.token_hex(32))
for key in ("BLOB_READ_WRITE_TOKEN", "VERCEL_ENV", "KV3_AI_KEY", "KV3_AI_MODEL", "KV3_AI_URL"):
    os.environ.pop(key, None)

from fastapi.testclient import TestClient
from pydantic import ValidationError
import app
from kundali.snapshot import Snapshot, instant_utc, from_facts

client = TestClient(app.app)
example = Snapshot.model_validate_json((ROOT / "integrations/kundali_mcp/example.json").read_bytes(), strict=True)
sample = example.chart
assert sample.natal.lagna.sign == "Gemini" and sample.natal.lagna.d9_sign == "Libra"
assert sample.period_at(instant_utc("2026-12-12T12:00:00+05:30")).antardasha == "Venus"
for row in sample.periods:
    if row.start >= sample.birth_utc:
        assert sample.period_at(row.start) == row
for t in [sample.birth_utc - dt.timedelta(seconds=1), sample.periods[-1].end_exclusive, dt.datetime(2026,1,1)]:
    try:
        sample.period_at(t)
        raise AssertionError("Invalid lookup accepted")
    except ValueError:
        pass
for mutate in (lambda d: d.update(snapshot_id="0"*64),
               lambda d: d["chart"].update(name="forbidden"),
               lambda d: d["chart"]["periods"][0].update(end_exclusive="2020-01-01T00:00:00Z"),
               lambda d: d["chart"]["options"].update(ayanamsa="kp")):
    doc = example.model_dump(mode="json")
    mutate(doc)
    try:
        Snapshot.model_validate(doc)
        raise AssertionError("Corrupted data accepted")
    except ValidationError:
        pass

body = dict(name="Synthetic Test", date="2000-01-01", time="16:16:00", place="Delhi",
            lat=28.6139, lon=77.209, tz_name="Asia/Kolkata", time_sure=True, ver="v7",
            v7_calc=dict(ayanamsa="raman", node="true", year="360"))
token = app.pay.issue_unlock(app.pay.bind_hash(app.ReportReq(**body)), "demo", "v7")[0]
clock = {"X-KV3-As-Of":"2024-05-20T06:30:00Z"}
headers = {**clock, "X-KV3-Chart-Data":"1", "X-Unlock-Token":token}


def post(route, b=body, h=headers):
    return client.post("/api/"+route, json=b, headers=h)


preview = post("report", h={**clock, "X-KV3-Chart-Data":"1"})
assert preview.headers["x-kv3-access"] == "preview" and "x-kv3-snapshot" not in preview.headers
assert "text/html" in preview.headers["content-type"] and "birth_utc" not in preview.text
assert post("facts", h={"X-KV3-As-Of":"2024-05-20"}).status_code == 422
assert post("facts", dict(body, v7_calc={"year":"bad"})).status_code == 422
full = post("report")
assert full.status_code == 200 and "no-store" in full.headers["cache-control"]
doc = full.json()["snapshot"]
snapshot = Snapshot.model_validate(doc)
assert snapshot.chart.options.model_dump() == body["v7_calc"]
assert snapshot.chart.natal.lagna.sign == "Gemini"
key = snapshot.snapshot_id
assert key == full.headers["x-kv3-snapshot"]
assert not any(x in json.dumps(doc) for x in (body["name"],body["place"],token,"partner","events","feedback"))
pinned = {**headers, "X-KV3-Snapshot":key, "X-KV3-As-Of":"2024-05-20T12:00:00+05:30"}
replay = post("report", dict(body,lang="hi"), pinned)
assert replay.json()["snapshot"] == doc and replay.json()["chart"] == full.json()["chart"]
public = post("facts", h=pinned)
assert public.json() == full.json()["chart"]
assert all(k not in public.text for k in ("birth_utc", body["date"], "adjustment_seconds", token))
assert post("facts", h={"X-KV3-As-Of":"2025-03-03T00:00:00Z"}).json()["snapshot_id"] == key
changed = dict(body, v7_calc=None)
assert post("facts",changed,pinned).status_code == 409
assert post("facts",changed,clock).json()["facts"]["lagna"]["en"] == "Taurus"
assert post("v7/calendar", h=pinned).headers["x-kv3-snapshot"] == key
bad = {**pinned,"X-KV3-Snapshot":"a"*64}
assert post("v7/calendar",h=bad).status_code == 409
with patch.object(app, "_chrome", return_value=True), patch("kundali.pdf_local.print_pdf",
        side_effect=lambda src,dst: Path(dst).write_bytes(b"%PDF")) as printer:
    assert post("pdf",h=pinned).headers["x-kv3-snapshot"] == key
    assert post("pdf",h=bad).status_code == 409 and printer.call_count == 1

# Force the rectifier to select a different time across the sign boundary.
def adjust(inp,base,*args):
    return dict(done=True, n=4, offset=4, conf="low", used=base+dt.timedelta(minutes=4), table=[], reason=None)


with patch("kundali.v7.report_v7.rectify", side_effect=adjust):
    shifted = post("report",changed).json()
    assert shifted["snapshot"]["chart"]["adjustment_seconds"] == 240
    assert shifted["chart"]["facts"]["lagna"]["en"] == "Gemini"

# Same build and effective instant must reproduce the full data, including the exact timeline.
corrected = dict(changed,time="16:20:00")
# The original purchase remains bound to the original birth details.
assert post("report",corrected).headers["x-kv3-access"] == "preview"
inp = app.norm_input(app._inp(app.ReportReq(**corrected)))
reference = app.compute(inp, dt.datetime(2024,5,20,12))
direct = from_facts(reference[3],inp).chart.model_dump(mode="json")
adjusted = shifted["snapshot"]["chart"]
assert {**adjusted, "adjustment_seconds":0} == direct
# A cross-platform reference can differ in the last digits of a double. Preserve all
# discrete fields exactly and require each longitude within 0.00036 arcseconds.
expected = sample.natal.model_dump(mode="json")
actual = direct["natal"]
for ref, result in zip([expected["lagna"], *expected["planets"]], [actual["lagna"], *actual["planets"]], strict=True):
    assert abs(ref.pop("absolute_degrees") - result.pop("absolute_degrees")) < 1e-7, (ref,result)
assert actual == expected, (actual,expected)


with patch.dict(os.environ, KV3_AI_KEY="test-only", KV3_AI_URL="https://test.invalid", KV3_AI_MODEL="fixture"):
    ctx = post("facts").json()
    signed = {k:ctx[k] for k in ("snapshot_id", "prompt", "signature")}
    signed["question"] = "What is my lagna?"
    with patch("urllib.request.urlopen") as urlopen, patch("routes.tools.compute", side_effect=AssertionError):
        response = MagicMock()
        response.read.return_value = b'{"choices":[{"message":{"content":"Gemini"}}]}'
        urlopen.return_value.__enter__.return_value = response
        assert post("ask",signed,{}).json()["answer"] == "Gemini"
        assert post("ask",dict(signed,prompt="changed"),{}).status_code == 409
        assert urlopen.call_count == 1
        sent = json.loads(urlopen.call_args.args[0].data)
        assert sent["messages"][0]["content"] == ctx["prompt"]
        assert all(k not in json.dumps(sent) for k in (key, body["date"], token, ctx["signature"]))
print("PASS snapshots across languages, chart settings, rectification, paid downloads and signed Ask")
