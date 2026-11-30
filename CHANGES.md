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

# Review of kundaliv3-rehauled-v6-v7.zip
- CRITICAL: V7 crashed for every chart (Arudha Lagna returned a tuple). Fixed. Arudha exception rule also corrected (7th-house case took the 4th, now the 10th from the house); Upapada benefits too.
- Verified independently: all 16 divisional charts (D1 to D60) match the Parashari formulas on 4000 random longitudes; KP sub-lords and Tara Bala rules are right.
- Hindi output: planet names in the house table, month names in turning points and best-window tables, calculation-options line, Jaimini karaka names are now Hindi.
- English: "open open", "1th" ordinal fixed.
- Repeated boilerplate: the five life stages no longer share one identical paragraph; health-window advice is said once.
- Home page: dark-mode accent button text 3.2:1 -> 5.9:1; text under 12px raised to 12px; buttons typed; skip link and main landmark; social preview tags.
- Tests: V3/V4 reference hashes re-recorded (only the brand text changed, checked by diff); catalogue and V2 tests updated to the new names; sheet of 18 V7 + 5 V6 edge-chart builds, all pass.
- Added IMPROVED_PROMPT.md.

# Shipping notes (her review kept; leftovers fixed so the build runs)
- Default UPI amount in /api/pay/config now follows the live V6 price (no leftover am=351).
- Leftover v3 defaults in pay.py and the home page now follow V6.
- The V6 tab script is hashed in the home CSP and bound in the parent, so the five topic tabs work inside the report sheet.
- Hard Times details still open for print and PDF (hookV7, print CSS, and the PDF helper). The under-16 wording is kept.
- If a version or language tab is clicked while a report is still building, that rebuild is queued instead of dropped.
