# kundali.lifebook: change log (this build)

- Both readings now use original consultation-style Hindi/English openings, practical career examples, direct supporting explanations and more natural period narratives. Dates retain the same chart calculations and now display completed age ranges. No personal sample reports, payment changes or calculation changes.

- Brand is now kundali.lifebook everywhere (site, reports, PDFs, calendar files, manifest, source download name).
- Two reports on sale: Basic Kundali / Janma Patrika (V6) ₹599 and Life Diary (V8) ₹499. The retired Life Book (V7) remains in the compatibility engine so paid reports and pending confirmations can reopen, but has no new checkout, coupon, demo, QR or public picker. Noindex recovery pages remain at /v7 and /lifebook.
- Legal pages are short and plain: entertainment only, not advice, no legal obligation, use at your own risk. Owner details are read from environment variables and shown only when set (no placeholders).
- One short disclaimer module (kundali/disclaimer.py) is used by every report and PDF.
- Hindi: city names, month names, planet names and status notes; English grammar fixes.
- Install-to-home-screen (manifest and icons), skip link, dark-mode contrast fix.
- tools/backtest.py: measures timing accuracy against chance on real events.
- tests/: every suite renamed to neutral names; new suites for cleanup, catalogue, wording, hard-times chapter and security.

Internal storage keys that start with "kv3" are unchanged on purpose: renaming them would log out people who already unlocked a report in their browser.
