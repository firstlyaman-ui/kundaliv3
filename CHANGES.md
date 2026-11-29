# Changes in this build (base: kundaliv3-code.zip)

## New: chapter 4b "When times are hard" (kundali/v7/hardtimes.py)
- When the current period changes (only change dates, no difficult windows), with a note that a date is not a promise.
- Six situations (money or job, a hurting relationship, a health worry, grief, a setback, feeling low), each with a 7-day plan,
  a 30-day plan, what to go gently with, and words you can use.
- Small calming tools, "what you have already come through" prompts, and a plain "companion, not treatment" note.
- English / Hindi / Hinglish. Paid-full-book only (the free preview is unchanged).
- Rules enforced by tests/test_hard_times.py: no prediction of anything bad, no death / disease / dosha / gem / puja wording,
  at most the period-change dates.

## Fixes merged from the audit (see V7_AUDIT_AND_ROADMAP.md)
- Security: demo unlock refused on Vercel production unless ALLOW_DEMO=1; chunked POST bodies refused; screenshot cap 4.4 MB.
- "1th / 2th / 3th house" -> 1st / 2nd / 3rd; "Aquariius" typo in yoga text.
- Strengths vs care areas: a benefic that is debilitated or sits with Saturn / Mars / Rahu / Ketu is no longer a plain strength;
  a house cannot be both; 6th-house malefics are not listed as a burden; "Among your strengths:" grammar.
- Birth-time check: honest wording when no clearly better time was found; new fit check ("the chart supports N of your M events;
  about X would match by chance").
- Exact dasha-change months in "Past turning points", with what each new period is about.
- Sections numbered in reading order (16 past-years check, 17 appendix, 18 method).

## Not changed (needs your decision)
- Brand name "Shubham Kedia" on cover and footer.
- tests/test_v7_sheet_toggle.py needs its own server and venv path (/workspace/kundali-venv); it could not run here.

# Review round on kundaliv3-code-v7-upgraded.zip (see V7_PACKAGE_REVIEW_AND_BENCHMARK.md)
- V6 Complete Collection no longer crashes for older births (Yogini table, Sade Sati cycle names), both heads_v3.py copies.
- Terms / price line and home-page price placeholder match the two-product catalogue (V6 599, V7 699).
- Birth-date validation (not before 1900, not in the future, a real date).
- V7: three different practices, cover wording for the birth-time check, English daiva / purushakara sentence restored.
- PDF helper escape warning fixed.
- New tests: tests/test_old_births_and_inputs.py, tests/test_catalogue.py. tests/test_version_pricing.py is stale (old five products).

# Second pass: "do all necessary changes"
- V7 yoga rows now show a plain, cautious meaning (EN and HI), not the classical rule.
- Already-married readers see "your marriage or partner" instead of "marriage or a serious partnership".
- Lucky numbers / numerology moved under "Optional traditional cues", separate from the timing analysis.
- Retired the stale five-product pricing test; added tests/test_wording_fixes.py.
- Added DEPLOY_CHECKLIST.md (env vars, Vercel Firewall rate limits, post-deploy checks).

# Shipping notes (catalogue kept; leftovers fixed so the build runs)
- Leftover v3 defaults in pay.py and the home page, and ₹251 placeholders, now follow V6 ₹599.
- The V6 tab script is hashed in the home CSP and also bound in the parent, so the four tabs work inside the report sheet.
- Hard Times details still open for print and PDF (hookV7, print CSS, and the PDF helper). The under-16 wording from this ZIP is kept.
- If a version or language tab is clicked while a report is still building, that rebuild is queued instead of dropped.
