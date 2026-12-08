"""Birth-time check: shape, determinism, and that random answers never claim high confidence."""
import datetime as dt, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import norm_input, _inp, Person
from kundali.birthtime import check, questions_public, QUESTIONS

def inp(t="10:30"):
    return norm_input(_inp(Person(name="T", gender="M", date="1990-05-14", time=t, lat=28.61, lon=77.21, tz=5.5, place="Delhi")))

fails = 0
def ok(c, msg):
    global fails
    if not c: fails += 1; print("FAIL", msg)

qs = questions_public()
ok(len(qs) >= 5 and all(q["options"] for q in qs), "questions present")
ok(all(set(o) == {"id", "en", "hi"} for q in qs for o in q["options"]), "no weights leak")
i = inp(); base = dt.datetime(i["Y"], i["M"], i["D"], i["h"], i["mi"])
ok(check(i, base, 60, {}, [], "M")["ok"] is False, "nothing given -> not ok")
ev = [dict(kind="marriage", year=2016, month=2, certainty="sure"), dict(kind="job", year=2012, certainty="fairly")]
a = {q[0]: q[5][0][0] for q in QUESTIONS}
r1 = check(i, base, 60, a, ev, "M"); r2 = check(i, base, 60, a, ev, "M")
ok(r1["ok"] and r1["windows"] and r1["lagnas"], "result shape")
ok(r1["windows"][0]["suggest"] == r2["windows"][0]["suggest"] and r1["confidence"] == r2["confidence"], "deterministic")
ok(abs(sum(l["prob"] for l in r1["lagnas"]) - 1) < 0.05, "lagna probabilities sum to 1")
rng = random.Random(7)
for _ in range(10):
    ra = {q[0]: rng.choice(q[5])[0] for q in QUESTIONS}
    ok(check(i, base, 120, ra, [], "M")["confidence"] != "high", "random answers alone never high")
print("birthtime fails=%d" % fails); sys.exit(1 if fails else 0)
