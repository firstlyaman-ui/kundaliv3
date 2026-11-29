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

## Polish after review
- Print/PDF: Hard Times `<details>` open on `beforeprint` and restore on `afterprint`; print CSS shows their contents; server-side PDF opens them before Chrome prints (headless Chrome does not fire `beforeprint`). The same listeners are bound in the parent `hookV7` so CSP cannot block them.
- Under 16: adult situations (money/job, a relationship that is ending, alcohol / late-night screens) are omitted, with a short parent-or-carer note, in the same style as section 13.
- English wording: "Saturn's kantaka stretch" is now "Saturn's demanding transit stretch". Other bare Sanskrit in the English Life Book (Amatyakaraka, Dashamsa, Upapada, Darakaraka, Mangal dosha, Varsheshwara, Panchavargeeya) is given a plain-English gloss; Hindi is unchanged.
