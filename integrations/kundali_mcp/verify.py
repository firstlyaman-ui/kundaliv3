"""Exercise the bundled synthetic chart over real stdio, including a fresh process."""
import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters, stdio_client


async def run():
    root = Path(__file__).resolve().parent
    params = StdioServerParameters(command=sys.executable, args=[
        str(root / "server.py"), "--snapshot", str(root / "example.json")])
    async with stdio_client(params) as (read, write), ClientSession(read, write) as client:
        await client.initialize()
        tools = (await client.list_tools()).tools
        assert {t.name for t in tools} == {"get_chart", "get_dasha", "get_baby_names", "get_gemstone"}
        assert all(t.annotations.read_only_hint for t in tools)

        async def call(tool, **kwargs):
            answer = await client.call_tool(tool, kwargs)
            assert not answer.is_error, answer.content
            return answer.structured_content

        chart = await call("get_chart")
        assert not {"birth_utc", "offset_seconds", "adjustment_seconds", "periods"} & chart.keys()
        assert chart["natal"]["lagna"]["sign"] == "Gemini"
        assert chart["natal"]["lagna"]["d9_sign"] == "Libra"
        assert chart["natal"]["nakshatra"] == "Swati" and chart["natal"]["pada"] == 4
        for _ in range(10):
            assert await call("get_chart") == chart
        key = chart["snapshot_id"]
        d = await call("get_dasha", snapshot_id=key, as_of="2026-12-12T12:00:00+05:30")
        assert d == await call("get_dasha", snapshot_id=key, as_of="2026-12-12T06:30:00Z")
        assert d["mahadasha"] == "Saturn" and d["antardasha"] == "Venus"
        assert d["end_exclusive"].startswith("2027-06-24T20:43:56")  # June 25 in India
        nxt = await call("get_dasha", snapshot_id=key, as_of=d["end_exclusive"])
        assert nxt["antardasha"] == "Sun"
        for snapshot_id, as_of in [("unknown", d["end_exclusive"]), (key, "invalid"), (key, "2026-12-12"),
                                   (key, "1999-12-31T00:00:00Z"), (key, "2120-01-01T00:00:00Z")]:
            assert (await client.call_tool("get_dasha", dict(snapshot_id=snapshot_id, as_of=as_of))).is_error
        names = await call("get_baby_names", snapshot_id=key)
        gem = await call("get_gemstone", snapshot_id=key)
        assert names["syllable"] == "ता" and [n["en"] for n in names["names"]] == ["Tara","Tarak"]
        assert gem["stone"] == "Emerald" and len(gem["sources"]) == 4
        for tool in ("get_baby_names", "get_gemstone"):
            assert (await client.call_tool(tool, {"snapshot_id":"other"})).is_error
        return chart, d, nxt, names, gem


async def main():
    first = await run()
    assert first == await run()
    print("PASS — repeat reads, restart, offset, period boundary, privacy and invalid requests")


if __name__ == "__main__":
    asyncio.run(main())
