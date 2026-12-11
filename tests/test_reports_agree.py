"""The Life Book and the Life Diary read the same chart, so each part of life must lean the same way in both. The Diary
used to score its chapters on its own and could open "your career is well supported" where the Life Book said "Weak".
Now, for every part of life both reports cover, the Diary never opens with the supportive answer when the shared
reading calls it weak or hard, nor with the hardest answer when the shared reading calls it strong or very strong.
20 charts spread over 1950-2015. Run: python tests/test_reports_agree.py"""
import sys, random, datetime as dt, io, contextlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "vendor"))
with contextlib.redirect_stdout(io.StringIO()):
    import app
    from kundali.books.base import prepare
    from kundali.books import diary_text as D
import html as _h
from kundali.builder import make_report
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}"))
    if not cond: fails.append(name)

SHARED = {'mind': 'mind', 'education': 'education', 'career': 'career', 'money': 'money', 'marriage': 'marriage',
          'children': 'children', 'health': 'health', 'home': 'property', 'conflict': 'conflict', 'foreign': 'foreign', 'faith': 'spirit'}
def en(x): return x[1] if isinstance(x, tuple) else x
rnd = random.Random(11)
bad, seen = [], 0
for i in range(20):
    y, m, d = rnd.randint(1950, 2015), rnd.randint(1, 12), rnd.randint(1, 28)
    req = app.ReportReq(name="Test Person", gender=rnd.choice("MF"), date=f"{y}-{m:02d}-{d:02d}",
                        time=f"{rnd.randint(0, 23):02d}:{rnd.randint(0, 59):02d}", lat=round(rnd.uniform(9, 31), 4),
                        lon=round(rnd.uniform(70, 92), 4), tz_name="Asia/Kolkata", place="Test", ver="v8", lang="en")
    with contextlib.redirect_stdout(io.StringIO()):
        inp, L, now, comp = app._build(req)
        page, _ = make_report("v8", dict(inp), "en", now, comp)
        _, _, _, R = prepare(dict(inp), "en", now, comp)
    text = _h.unescape(page)
    for dk, rk in SHARED.items():
        lvl = R.area(rk)['level']; seen += 1
        ans = [en(a) for a in D.ANSWER[dk]]
        if lvl in ('weak', 'hard') and ans[0] in text: bad.append(f"{y}-{m:02d}-{d:02d} {dk}: diary supportive, reading {lvl}")
        if lvl in ('strong', 'very strong') and ans[2] in text: bad.append(f"{y}-{m:02d}-{d:02d} {dk}: diary against, reading {lvl}")
check(f"the Diary and the shared reading lean the same way ({seen} chapters)", not bad, "; ".join(bad[:6]))

print("\n" + ("ALL PASSED" if not fails else "FAILED: " + ", ".join(fails)))
sys.exit(1 if fails else 0)
