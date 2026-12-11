"""A paid unlock must keep working: for years, after a site update that adds request fields, after the buyer fixes the
name or place text, and after the signing secret is changed (with the old one kept in UNLOCK_TOKEN_SECRET_OLD).
Tokens made before this change still open. Uses a generic Lucknow chart. Never prints secrets.
Run: python tests/test_unlock_lasts.py"""
import os, sys, time, json, hmac, hashlib, secrets
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
os.environ["UNLOCK_TOKEN_SECRET"] = secrets.token_hex(16)
for k in ("UNLOCK_TOKEN_SECRET_OLD", "RAZORPAY_KEY_ID", "RAZORPAY_KEY_SECRET", "VERCEL_ENV"): os.environ.pop(k, None)
import pay
from app import ReportReq
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}"))
    if not cond: fails.append(name)

base = dict(name="Test Person", gender="M", date="1990-05-17", time="10:30", place="Lucknow, Uttar Pradesh",
            lat=26.8467, lon=80.9462, tz_name="Asia/Kolkata", ver="v7")
r = ReportReq(**base)
tok, exp = pay.issue_unlock(pay.bind_hash(r), "pay_test", "v7")
check("unlock lasts at least five years", exp - time.time() > 5 * 365 * 86400, str(exp - time.time()))
check("token opens its own chart", pay.check_unlock(tok, pay.bind_keys(r), "v7"))
check("token does not open another product", not pay.check_unlock(tok, pay.bind_keys(r), "v6"))

same = [dict(name="test person"), dict(name="Test  Kumar"), dict(place="Lucknow"), dict(place_hi="लखनऊ"),
        dict(country="India"), dict(time="10:30:00"), dict(gender="Male"), dict(lat=26.846701), dict(name_hi="टेस्ट"),
        dict(called="Testu"), dict(time_sure=True), dict(lang="hi"), dict(ver="v7")]
for ch in same:
    r2 = ReportReq(**{**base, **ch})
    check(f"still open after changing {list(ch)[0]}", pay.check_unlock(tok, pay.bind_keys(r2), "v7"))
for ch in (dict(date="1990-05-18"), dict(time="10:31"), dict(lat=26.9), dict(lon=81.0), dict(tz_name="Asia/Dubai"),
           dict(gender="F"), dict(clock="bombay")):
    r2 = ReportReq(**{**base, **ch})
    check(f"locked for a different chart ({list(ch)[0]})", not pay.check_unlock(tok, pay.bind_keys(r2), "v7"))

# a later site version adds a field to the request: the chart key must not change
class Later(ReportReq):
    new_option: str | None = "x"
check("a new request field leaves the key the same", pay.bind_hash(Later(**base)) == pay.bind_hash(r))

# tokens and UPI records made with the old (version 1) key still open
old = pay._sign({"h": pay.bind_hash_v1(r), "exp": int(time.time()) + 3600, "langs": "en,hi,bi", "pid": "old", "v": "v7"}, "unlock")
check("an unlock from before the change still opens", pay.check_unlock(old, pay.bind_keys(r), "v7"))

# the signing secret can be changed: the old value moves to UNLOCK_TOKEN_SECRET_OLD
first = os.environ["UNLOCK_TOKEN_SECRET"]
os.environ["UNLOCK_TOKEN_SECRET"] = secrets.token_hex(16)
check("a new secret alone locks old unlocks (shows the old one is needed)", not pay.check_unlock(tok, pay.bind_keys(r), "v7"))
os.environ["UNLOCK_TOKEN_SECRET_OLD"] = first
check("with the old secret kept, old unlocks still open", pay.check_unlock(tok, pay.bind_keys(r), "v7"))
tok2, _ = pay.issue_unlock(pay.bind_hash(r), "pay_new", "v7")
check("new unlocks open under the new secret", pay.check_unlock(tok2, pay.bind_keys(r), "v7"))
os.environ.pop("UNLOCK_TOKEN_SECRET_OLD")
check("forged token is refused", not pay.check_unlock(tok2[:-3] + "abc", pay.bind_keys(r), "v7"))

# the chart key is pinned: if this changes, every paid unlock would lock again
os.environ["UNLOCK_TOKEN_SECRET"] = "pinned-test-secret-not-real"
pin = pay.bind_hash(ReportReq(**base))
check("chart key format is version 2", pin.startswith("2") and len(pin) == 25, pin)
check("chart key is pinned", pin == "2" + pay._b64(hmac.new(b"pinned-test-secret-not-real", b"bind2|" + json.dumps(
    {"a": {"d": "1990-05-17", "t": "10:30:00", "la": "26.8467", "lo": "80.9462", "z": "Asia/Kolkata", "c": "", "g": "M"}, "p": None},
    sort_keys=True).encode(), hashlib.sha256).digest()[:18]))

print("\nALL PASSED" if not fails else f"\n{len(fails)} failed: " + ", ".join(fails))
sys.exit(1 if fails else 0)
