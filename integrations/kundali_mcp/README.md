# KundaliV3 chart reader

Read a single chart in a local MCP client. Python 3.12 is tested. The web calculator and the MCP reader run separately. The reader only needs the files in this kit. The full app does not require MCP.

## Use the demo first

From the unzipped folder or repository root, run the following commands.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r integrations/kundali_mcp/requirements.txt
.venv/bin/python integrations/kundali_mcp/verify.py
```

On Windows use `.venv\Scripts\python.exe`. The verification starts two real stdio sessions, repeats requests, checks UTC conversion and the exact end boundary, and sends deliberately invalid inputs. Expected tool errors may appear on stderr. Look for PASS on stdout.

Configure your MCP host to launch a local stdio server. This snippet uses the common mcpServers format. Replace all three paths with absolute paths on the computer running the host.

```json
{
  "mcpServers": {
    "kundali": {
      "command": "/path/to/kit/.venv/bin/python",
      "args": ["/path/to/kit/integrations/kundali_mcp/server.py", "--snapshot", "/path/to/kit/integrations/kundali_mcp/example.json"]
    }
  }
}
```

Try asking “Read get_chart. Give me the ascendant, D9 ascendant, Moon star and pada. Use that snapshot ID in get_dasha at 2026-12-12T12:00:00+05:30. Keep interpretation separate.”

The synthetic Delhi chart uses 2000-01-01 16:20 IST at 28.6139 N, 77.209 E. Expect Gemini, Libra, Swati 4 and Saturn–Venus. The next period starts on June 25 in India, June 24 UTC. The chosen instant must include an offset or Z. Every interval includes its start and excludes its end. Queries before birth or beyond the calculated timeline return an error.

## Two more lookups in version 1.1

Use get_baby_names or get_gemstone with the ID from get_chart. The sample returns the sound ता (Ta), Tara and Tarak, and a symbolic Mercury association with emerald. Keep the distinction between the traditional sound and a listed alternative. Ask the assistant to quote the returned names and source notes without inventing other choices. The result comes from the selected snapshot’s settings and effective birth time. The standalone web tools default to Lahiri and the entered time.

## Use a private chart

In a build with the snapshot feature, open a full unlocked report. Choose **Chart data** and **Download chart JSON**. Point the last argument at this private file. Restart the MCP process to change charts. No tool can select a file. The server loads once, checks the schema and checksum, and does no astronomical recalculation, network transfer or database lookup.

Treat the file as sensitive. It includes the effective birth instant, offset, any time adjustment, positions and full two-level Vimshottari timeline. Keep it outside source control, public folders and chat uploads. The MCP tools omit the birth instant, offset, input adjustment and full timeline. Planetary positions, period dates and the stable ID may still identify a person. The MCP host or its model provider may receive tool results. Use a trusted host with permission from the chart owner. Delete downloads separately from browser data.

## What remains constant

The SHA-256 ID covers the normalized version-1 chart, settings, calculation code fingerprint, Swiss Ephemeris version and data-file fingerprint. It excludes the reading date, report language, name, place label, partner, events, AI messages and payments. It detects accidental edits. Anyone able to rewrite a file can also compute a checksum. The checksum proves neither authorship nor accuracy. A different software build, rectification or convention can produce a different ID. Keep the export for exact future readings. D1 and D9 signs use the calculated longitude, never a rounded display value. Lagna boundary distances are in arcseconds. Houses here use whole signs.

The same file and instant return the same structured chart and period. AI wording, interpretation, numerology derived from names, current transits and forecasts have different inputs and are outside that guarantee.

## Web integration

* Standard report requests still return HTML. With X-KV3-Chart-Data set to 1, a full report additionally returns the validated snapshot and compact Ask context in JSON. Locked previews remain HTML. Only the explicit download saves the full file. An existing locally saved purchase remembers the ID to flag changes on reopening.
* The report API, server PDF, calendar and free facts endpoint support X-KV3-Snapshot and X-KV3-As-Of headers. Send the returned values to pin the chart and reading instant. A different computed ID returns HTTP 409. The web app uses the chart’s resolved fixed birth offset for engine date comparisons. The MCP API accepts dates throughout the calculated timeline. The web API restricts reading dates to the present or past.
* Ask uses the final chart after any birth-time adjustment. A same-tab transfer temporarily stores the compact context in session storage. The tools page takes it once and resets consent. With server AI enabled the prompt is signed. Neither raw input details nor payment tokens need to be replayed to ask a question. The standalone facts endpoint accepts a full v7_calc object with ayanamsa, node and year.
* The adapter is optional. Its only runtime dependency is the official MCP SDK and that SDK’s dependencies. The example and the verification script use synthetic data.
