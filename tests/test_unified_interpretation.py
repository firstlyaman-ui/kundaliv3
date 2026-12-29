"""Fresh topic evidence: actual charts, all languages, and synthetic relation countercases."""
from pathlib import Path
import sys
import datetime as dt
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kundali.engine import Chart, LORD, PL
from kundali.analysis import Facts
from kundali.unified.interpretation import topic_readings, _relation

NOW = dt.datetime(2026, 12, 29, 12)
for dob, child in (((1990, 1, 1, 12, 0, 0), False), ((2026, 1, 15, 9, 20, 0), True)):
    chart = Chart("Fictional sample", dob, 5.5, 28.6139, 77.209, "Delhi")
    facts = Facts(chart, {"shadbala":{"ratio":[1]*7}}, {}, NOW)
    assert facts.child is child
    all_cards = {}
    for lang in ("en","hi","hl","bi"):
        cards = topic_readings(facts, lang)
        assert len(cards) == (4 if child else 8)
        assert all(set(c) == {"title","question","reading","summary","evidence","limitations"} for c in cards)
        assert all(c["reading"] and c["summary"] and c["question"] and c["limitations"] and len(c["evidence"]) >= 2 for c in cards)
        all_cards[lang] = cards
        # Stable exact natal evidence instead of generated facts.
        for card, h in zip(cards, (5,4,3,1) if child else (10,5,2,7,4,4,9,1)):
            actual = facts.lord(h)
            pos = facts.h_of(actual)
            if lang == "en":
                assert card["evidence"][0] == f"House {h} is ruled by {actual}, placed in house {pos}."
            if lang == "bi":
                assert "\n" in card["title"] and "\n" in card["evidence"][0]
        if child and lang == "en":
            headings = " ".join(c["title"] + c["question"] for c in cards).lower()
            assert all(x not in headings for x in ("marriage","money","career","property","fertility","income"))
        print("PASS actual chart", "child" if child else "adult", lang, flush=True)
    assert all_cards["en"][0]["title"] != all_cards["hl"][0]["title"]
    assert all_cards["en"][0]["title"] != all_cards["hi"][0]["title"]
assert topic_readings(facts, "hinglish")==topic_readings(facts, "hl")


class Synthetic:
    """Controlled facts to exercise cases without invented chart evidence."""
    child = False
    lag = 0  # Aries; tenth Saturn, sixth Mercury, seventh Venus.
    def __init__(self):
        self.P = {p: dict(house=h,sign=h-1,dig="neutral",combust=False,retro=False) for p,h in zip(PL,(1,2,3,4,5,6,7,8,9))}
    def lord(self,h): return LORD[(self.lag+h-1)%12]
    def h_of(self,p): return self.P[p]["house"]
    def place(self,p,h): self.P[p].update(house=h,sign=h-1)
    def occ(self,h): return [p for p in PL if self.h_of(p)==h]
    def aspected_by(self,h):
        offsets={"Mars":(4,7,8),"Jupiter":(5,7,9),"Saturn":(3,7,10)}
        return [p for p in PL[:7] if any((self.h_of(p)+k-2)%12+1==h for k in offsets.get(p,(7,)))]
    def conj(self,p,q): return self.P[p]["sign"]==self.P[q]["sign"]
    def exch(self,p,q): return self.lord(self.h_of(p))==q and self.lord(self.h_of(q))==p
    def mutual7(self,p,q): return (self.h_of(p)-self.h_of(q))%12==6

f=Synthetic()
f.place("Saturn",6);f.place("Mercury",10)
assert _relation(f,10,6)=="exchange"
f.place("Venus",6)
assert _relation(f,10,7)=="conjunction"
f.P["Saturn"].update(dig="debilitated",combust=True)
career=topic_readings(f,"en")[0]
assert "Both the service and partnership houses" in career["reading"]
assert "rather than a verdict of failure" in career["reading"]
assert "Combustion" in career["reading"]
assert any("exchange signs" in e for e in career["evidence"])
assert any("share a sign" in e for e in career["evidence"])
# A Rahu occupant is recorded; node aspects are never included.
f.place("Rahu",10)
e=topic_readings(f,"en")[0]["evidence"]
influences=next(x for x in e if "occupants" in x)
assert "Rahu" in influences.split("classical aspects")[0]
assert "Rahu" not in influences.split("classical aspects")[1]
assert "Ketu" not in influences.split("classical aspects")[1]
print("PASS synthetic exact exchange, conjunction, both career connections, debility, combustion, node aspect exclusion")
