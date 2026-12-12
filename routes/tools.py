"""Free tools: daily Panchang, chart facts for the chat, the chat itself and the tools page.
Split out of app.py so the main file holds only the report and payment routes."""
from fastapi import APIRouter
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

def _facts(p: Person):
    from kundali.tools import chart_facts, numbers_for, fallback_answers, chat_prompt
    inp = norm_input(_inp(p))
    now = dt.datetime.now(ZoneInfo("Asia/Kolkata")).replace(tzinfo=None)
    comp = compute(inp, now)
    if comp[3].cur_md is None:
        raise HTTPException(422, "This birth date is too far back: the dasha periods for this chart ended before today")
    f = chart_facts(comp[3], numbers_for(dt.date(inp["Y"], inp["M"], inp["D"]), inp["name_en"], now))
    del inp, comp
    return f, fallback_answers(f), chat_prompt(f)

@router.post("/api/facts")
def api_facts(p: Person):
    """What the chart says, without the birth data: for the chat, the career finder and the share card. Nothing is stored."""
    f, A, prompt = _facts(p)
    return JSONResponse({"facts": f, "answers": A, "prompt": prompt, "server_ai": _ai_on()}, headers=NOSTORE)

def _ai_on():
    return bool(os.environ.get("KV3_AI_KEY") and os.environ.get("KV3_AI_URL") and os.environ.get("KV3_AI_MODEL"))

class AskReq(Person):
    question: str = Field(min_length=1, max_length=500)
    history: list[str] | None = Field(default=None, max_length=6)

@router.post("/api/ask")
def api_ask(r: AskReq):
    """Optional: answers through a paid or keyed chat service set in the server's settings (off unless all three
    KV3_AI_URL, KV3_AI_KEY and KV3_AI_MODEL are set). Without them the tools page uses the free service from the browser."""
    if not _ai_on(): raise HTTPException(404, "Not available")
    import json as _json, urllib.request as _ur
    f, A, prompt = _facts(r)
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
def tools_page():
    return HTMLResponse(TOOLS_HTML, headers={"Cache-Control": "public, max-age=300", "Content-Security-Policy": CSP_TOOLS})
