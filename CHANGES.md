# kundali.lifebook: change log (this build)

- Brand is now kundali.lifebook everywhere (site, reports, PDFs, calendar files, manifest, source download name).
- Two products only: the complete kundali report and the life book. Old product names, old report-version labels and old version numbers are gone from the site, the reports, the PDFs, the admin pages, the code, the tests and the file names. Any old token or name is simply read as the complete report, so people who already paid keep access.
- Legal pages are short and plain: entertainment only, not advice, no legal obligation, use at your own risk. Owner details are read from environment variables and shown only when set (no placeholders).
- One short disclaimer module (kundali/disclaimer.py) is used by every report and PDF.
- Hindi: city names, month names, planet names and status notes; English grammar fixes.
- Install-to-home-screen (manifest and icons), skip link, dark-mode contrast fix.
- tools/backtest.py: measures timing accuracy against chance on real events.
- tests/: every suite renamed to neutral names; new suites for cleanup, catalogue, wording, hard-times chapter and security.

Internal storage keys that start with "kv3" are unchanged on purpose: renaming them would log out people who already unlocked a report in their browser.
