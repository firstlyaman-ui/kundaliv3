"""Read-aloud must work only for the report this browser has unlocked: no token, a token for another chart or another
product, or a missing report all get 402. The voice service is replaced by a stub, so nothing leaves the machine.
Run: python tests/test_tts_locked.py"""
import os, sys, types, secrets
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
os.environ["UNLOCK_TOKEN_SECRET"] = secrets.token_hex(16)
for k in ("UNLOCK_TOKEN_SECRET_OLD", "RAZORPAY_KEY_ID", "RAZORPAY_KEY_SECRET", "VERCEL_ENV"): os.environ.pop(k, None)

class _Comm:
    def __init__(self, text, voice): self.voice = voice
    async def stream(self):
        yield {"type": "audio", "data": b"ID3fake-" + self.voice.encode()}
sys.modules["edge_tts"] = types.SimpleNamespace(Communicate=_Comm)

import pay
from app import app, ReportReq
from fastapi.testclient import TestClient
c = TestClient(app)
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}"))
    if not cond: fails.append(name)

base = dict(name="Test Person", gender="M", date="1990-05-17", time="10:30", place="Lucknow, Uttar Pradesh",
            lat=26.8467, lon=80.9462, tz_name="Asia/Kolkata", ver="v7")
r = ReportReq(**base)
tok, _ = pay.issue_unlock(pay.bind_hash(r), "pay_test", "v7")
other = {**base, "date": "1991-01-01"}
def say(report, token=None, ip="10.9.0.1"):
    h = {"X-Forwarded-For": ip}
    if token: h["X-Unlock-Token"] = token
    body = {"text": "A short line to read.", "lang": "en"}
    if report is not None: body["report"] = report
    return c.post("/api/tts", json=body, headers=h)

check("no token: locked", say(base).status_code == 402)
check("token but no report: locked", say(None, tok).status_code == 402)
check("token for another chart: locked", say(other, tok).status_code == 402)
check("token for another product: locked", say({**base, "ver": "v6"}, tok).status_code == 402)
res = say(base, tok)
check("own unlocked report: audio", res.status_code == 200 and res.headers.get("content-type", "").startswith("audio/"), str(res.status_code))
res = c.post("/api/tts", json={"text": "x" * 2001, "lang": "en", "report": base}, headers={"X-Unlock-Token": tok, "X-Forwarded-For": "10.9.0.2"})
check("very long text is refused", res.status_code == 422, str(res.status_code))
codes = [say(base, tok, ip="10.9.0.3").status_code for _ in range(10)]
check("repeat calls are limited", 429 in codes, str(codes))
print("ALL PASS" if not fails else f"{len(fails)} FAILED")
sys.exit(1 if fails else 0)
