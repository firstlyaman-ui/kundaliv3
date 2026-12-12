"""Read one KundaliV3 chart over local MCP stdio. No lookup, network or model."""
import argparse
from pathlib import Path
import sys
from typing import Any

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from kundali.birth_tools import baby_names, gemstone
from kundali.snapshot import Snapshot, instant_utc, boundary_distance


def load_snapshot(path: Path):
    if not path.is_file():
        raise ValueError("Select a regular file")
    with path.open("rb") as f:
        raw = f.read(128 * 1024 + 1)
    if len(raw) > 128 * 1024:
        raise ValueError("Chart too large")
    return Snapshot.model_validate_json(raw, strict=True)


def make_server(snapshot: Snapshot):
    server = MCPServer("KundaliV3", version="1.1.0", instructions=(
        "Use get_chart to read the selected chart. Use its snapshot_id with get_dasha. "
        "Ask for an explicit timestamp and offset if needed. Report calculated facts as given. "
        "Keep astrological interpretation separate from measured facts."))
    readonly = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)
    chart = snapshot.chart

    @server.tool(annotations=readonly, structured_output=True)
    def get_chart() -> dict[str, Any]:
        """Read the D1, D9, Moon star, pada, and conventions of the one selected chart."""
        data = chart.model_dump(mode="json", include={"schema_version", "engine_sha256", "swiss_version",
                                                     "ephemeris_sha256", "options", "natal"})
        data["lagna_boundary_arcseconds"] = boundary_distance(chart.natal.lagna.absolute_degrees)
        return {"snapshot_id": snapshot.snapshot_id, **data}

    @server.tool(annotations=readonly, structured_output=True)
    def get_dasha(snapshot_id: str, as_of: str) -> dict[str, Any]:
        """Find the Vimshottari period for an ISO timestamp with an explicit offset or Z. Times are UTC."""
        if snapshot_id != snapshot.snapshot_id:
            raise ToolError("The selected chart has changed. Read get_chart again.")
        try:
            instant = instant_utc(as_of)
            period = chart.period_at(instant)
        except (OverflowError, ValueError):
            raise ToolError("Use an ISO instant with a UTC offset within the calculated lifetime.") from None
        return {"snapshot_id": snapshot_id, "as_of_utc": instant.isoformat(),
                "options": chart.options.model_dump(), **period.model_dump(mode="json")}

    @server.tool(annotations=readonly, structured_output=True)
    def get_baby_names(snapshot_id: str) -> dict[str, Any]:
        """Read the exact Moon sound, any alternative, and two name ideas for the selected birth chart."""
        if snapshot_id != snapshot.snapshot_id:
            raise ToolError("The selected chart has changed. Read get_chart again.")
        n = chart.natal
        return {"snapshot_id": snapshot_id, "options": chart.options.model_dump(),
                **baby_names(n.nakshatra, n.pada)}

    @server.tool(annotations=readonly, structured_output=True)
    def get_gemstone(snapshot_id: str) -> dict[str, Any]:
        """Traditional Lagna association only. Include the source list and note. Never prescribe a purchase."""
        if snapshot_id != snapshot.snapshot_id:
            raise ToolError("The selected chart has changed. Read get_chart again.")
        asc = chart.natal.lagna
        return {"snapshot_id": snapshot_id, "options": chart.options.model_dump(),
                **gemstone(asc.sign, asc.absolute_degrees)}

    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, required=True)
    args = parser.parse_args()
    try:
        selected = load_snapshot(args.snapshot)
    except (ValueError, OSError):
        parser.error("Cannot open this chart. Choose an intact KundaliV3 v1 export.")
    make_server(selected).run(transport="stdio")
