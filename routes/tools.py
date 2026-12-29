"""Free tools: daily Panchang, chart facts for the chat, the chat itself and the tools page.
Split out of app.py so the main file holds only the report and payment routes."""
import hmac

from fastapi import APIRouter, Request
from kundali.snapshot import Digest, Options, from_facts
from app import _chart_now, _chart_headers
from app import (BaseModel, CSP_TOOLS, Field, HTMLResponse, HTTPException, JSONResponse, NOSTORE, Person, TOOLS_HTML, ZoneInfo, _inp, _json, compute, dt, field_validator, logging, norm_input, os)

router = APIRouter()

# ---------------- free tools: daily Panchang, chart facts for the chat, career finder, share card ----------------
class PanchangReq(BaseModel):
    date: str = Field(max_length=10, pattern=r"^\d{4}-\d{2}-\d{2}$")
    place: str = Field(default="", max_length=160)
    lat: float = Field(ge=-66.5, le=66.5)
    lon: float = Field(ge=-180, le=180)
    tz: float | None = Field(default=None, ge=-14, le=14)
    tz_name: str | None = Field(default=None, max_length=64)
    @field_validator("place", mode="before")
    @classmethod
    def _clean_place(cls, v): return Person._clean_text(v)
    @field_validator("tz_name", mode="before")
    @classmethod
    def _clean_tzn(cls, v): return Person._clean_tz(v)

@router.post("/api/panchang")
def api_panchang(r: PanchangReq):
    from kundali.tools import day_panchang
    try: d = dt.date.fromisoformat(r.date)
    except ValueError: raise HTTPException(422, "Not a real calendar date.")
    if not (1900 <= d.year <= 2100): raise HTTPException(422, "Pick a date between 1900 and 2100.")
    tz = r.tz
    if tz is None:
        try: tz = dt.datetime(d.year, d.month, d.day, 12, tzinfo=ZoneInfo(r.tz_name or "Asia/Kolkata")).utcoffset().total_seconds() / 3600
        except (ValueError, KeyError, OSError): raise HTTPException(422, "Unknown time zone")
    from kundali.v7.tech import calc_context
    with calc_context(None):
        return JSONResponse(day_panchang(d, r.lat, r.lon, tz, r.place.strip() or f"{r.lat:.2f}, {r.lon:.2f}"), headers={"Cache-Control": "no-store"})

class BirthToolReq(Person):
    # Neither tool needs a name, sex or other personal profile information.
    name: str = Field(default="Chart", min_length=1, max_length=80)
    v7_calc: Options | None = None


@router.post("/api/birth-tools/{tool}")
def birth_tool(tool: str, p: BirthToolReq):
    """Use only natal data, independent of the date of the reading."""
    from kundali.birth_tools import baby_names, gemstone
    from kundali.compute import make_chart
    from kundali.engine import NAK, NAK_HI, SIGNS, SIGNS_HI, PL_HI
    from kundali.v7.tech import calc_context
    if tool not in ("names", "gems"):
        raise HTTPException(404, "Unknown tool")
    inp = _inp(p)
    with calc_context(p.v7_calc.model_dump() if p.v7_calc else None) as opts:
        c = make_chart("", inp["Y"], inp["M"], inp["D"], inp["h"], inp["mi"], inp["s"],
                       inp["tz"], inp["lat"], inp["lon"], "", node=opts["node"])
        if tool == "names":
            moon = c.avakahada()
            result = baby_names(NAK[moon["nak"]], moon["pada"])
            result["nakshatra_hi"] = NAK_HI[moon["nak"]]
        else:
            result = gemstone(SIGNS[c.lagna], c.asc)
            result.update(lagna_hi=SIGNS_HI[c.lagna], ruler_hi=PL_HI[result["ruler"]])
        return JSONResponse({**result, "options": opts}, headers=NOSTORE)


class FactsPerson(Person):
    v7_calc: Options | None = None


def _sign_prompt(snapshot_id, prompt):
    # Bind the exact consented facts to this chart, independently of payment credentials.
    data = ("kundali-ask-v1|" + snapshot_id + "|" + prompt).encode()
    return hmac.digest(os.environ["KV3_AI_KEY"].encode(), data, "sha256").hex()


def chart_context(facts, inp, snapshot):
    from kundali.trust import boundary_note
    from kundali.tools import chart_facts, numbers_for, fallback_answers, chat_prompt
    from kundali.v7.tech import calc_context
    options = snapshot.chart.options.model_dump()
    with calc_context(options):
        numbers = numbers_for(facts.c.local.date(), inp["name_en"], facts.now)
        f = chart_facts(facts, numbers)
    current = f["dasha"]
    if current and facts.cur_ad:
        current["until"] = facts.T[facts.cur_ad][1].date().isoformat()
    lagna = snapshot.chart.natal.lagna
    f["lagna"].update(d9=lagna.d9_sign, absolute_degrees=lagna.absolute_degrees)
    date = facts.now.date().isoformat()
    f["text"] += (f"\nAs of {date} in the chart offset. Settings {options['ayanamsa']}, "
                  f"{options['node']} node, {options['year']} year. D9 ascendant {lagna.d9_sign}.")
    if current and current.get("until"):
        f["text"] += f" The current antardasha ends on {current['until']} in that offset."
    if edge := boundary_note(facts.c):
        f["boundary_note"] = edge
        f["text"] += " " + edge[1]
    prompt = chat_prompt(f)
    result = dict(facts=f, answers=fallback_answers(f), prompt=prompt, server_ai=_ai_on(),
                  snapshot_id=snapshot.snapshot_id, options=options, as_of_date=date)
    if result["server_ai"]:
        result["signature"] = _sign_prompt(snapshot.snapshot_id, prompt)
    return result


def _facts(p: FactsPerson, request):
    inp = norm_input(_inp(p))
    if p.v7_calc:
        inp["v7_calc"] = p.v7_calc.model_dump()
    now = _chart_now(inp, request)
    facts = compute(inp, now)[3]
    if facts.cur_md is None or now < facts.c.local:
        raise HTTPException(422, "The requested time is outside this chart's dasha timeline.")
    snapshot = from_facts(facts, inp)
    pins = _chart_headers(request, snapshot, facts)
    return chart_context(facts, inp, snapshot), pins


@router.post("/api/facts")
def api_facts(p: FactsPerson, request: Request):
    """Return the compact Ask context only. No original birth details or timeline."""
    data, pins = _facts(p, request)
    return JSONResponse(data, headers={**NOSTORE, **pins})

def _ai_on():
    return bool(os.environ.get("KV3_AI_KEY") and os.environ.get("KV3_AI_URL") and os.environ.get("KV3_AI_MODEL"))

class AskReq(FactsPerson):
    question: str = Field(min_length=1, max_length=500)
    history: list[str] | None = Field(default=None, max_length=6)


class SnapshotAsk(BaseModel):
    model_config = {"extra": "forbid"}
    snapshot_id: Digest
    prompt: str = Field(min_length=1, max_length=12000)
    signature: Digest
    question: str = Field(min_length=1, max_length=500)
    history: list[str] | None = Field(default=None, max_length=6)


@router.post("/api/ask")
def api_ask(r: SnapshotAsk | AskReq, request: Request):
    """Optional: answers through a paid or keyed chat service set in the server's settings (off unless all three
    KV3_AI_URL, KV3_AI_KEY and KV3_AI_MODEL are set). Without them the tools page uses the free service from the browser."""
    if not _ai_on(): raise HTTPException(404, "Not available")
    import json as _json, urllib.request as _ur
    if isinstance(r, SnapshotAsk):
        if not hmac.compare_digest(r.signature, _sign_prompt(r.snapshot_id, r.prompt)):
            raise HTTPException(409, "Reopen your chart before asking again.")
        prompt = r.prompt
    else:
        prompt = _facts(r, request)[0]["prompt"]
    msgs = [{"role": "system", "content": prompt}]
    for i, h in enumerate((r.history or [])[-6:]):
        msgs.append({"role": "user" if i % 2 == 0 else "assistant", "content": str(h)[:1500]})
    msgs.append({"role": "user", "content": r.question})
    body = _json.dumps({"model": os.environ["KV3_AI_MODEL"], "messages": msgs, "max_tokens": 600, "temperature": 0.4}).encode()
    req = _ur.Request(os.environ["KV3_AI_URL"].rstrip("/") + "/chat/completions", data=body, method="POST",
                      headers={"Content-Type": "application/json", "Authorization": "Bearer " + os.environ["KV3_AI_KEY"]})
    try:
        with _ur.urlopen(req, timeout=25) as resp:
            out = _json.loads(resp.read().decode())
        text = out["choices"][0]["message"]["content"].strip()
    except Exception:
        logging.getLogger("kv3").warning("chat service did not answer", exc_info=True)
        return JSONResponse({"busy": True}, 503, headers=NOSTORE)
    return JSONResponse({"answer": text[:4000]}, headers=NOSTORE)

@router.get("/tools", response_class=HTMLResponse)
def tools_page(request: Request):
    from app import _site
    from html import escape
    url = escape(_site(request) + "/tools", quote=True)
    page = TOOLS_HTML.replace("</head>", f'<link rel="canonical" href="{url}"><meta property="og:url" content="{url}"></head>', 1)
    return HTMLResponse(page, headers={"Cache-Control": "public, max-age=300", "Content-Security-Policy": CSP_TOOLS})
