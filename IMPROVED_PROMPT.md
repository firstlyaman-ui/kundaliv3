# Improved brief for the final review (use this for future rounds)

**Goal:** Prepare KundaliV3 (V6 Complete Kundali Report and V7 Life Book) as a release candidate.

**Inputs:** the zip, the buyer profile (Indian adults, mostly on phones, Hindi / English / Hinglish), the two products and prices (V6 Rs 599, V7 Rs 699).

**Do, in this order**
1. Build and run everything. Report crashes first (every version, 10 edge charts: leap day, midnight, 1935 and 1947 births, southern hemisphere, high latitude, Nepal, USA). Run all tests and say which could not run and why.
2. Package check: prices, product names, Terms, Refund, home page and checkout must agree; env vars; security; performance on one CPU (a build must stay well under 60 s).
3. Per version (V6, V7): read every word in English, Hindi and Hinglish for the same chart. Flag: wrong astrology, contradictions, repeated sentences, spelling, untranslated words inside Hindi, placeholders, tone that could frighten.
4. Verify any new calculation against an independent method (divisional charts, dashas, KP, Jaimini) before trusting it.
5. UI/UX: contrast (WCAG AA) in light and dark, minimum font sizes, tap targets, keyboard and screen-reader basics, print layout, mobile first.
6. Fix what is clear; list what needs my decision; do not change product names, prices, brand or legal wording without asking.

**Output:** (a) a short findings list ordered by severity, (b) the fixed zip, (c) a changelog, (d) tests added, (e) anything not verified.

**Rules:** no prediction of death or disease; no fear or paid-remedy upsell; keep every version's tests green; say plainly when something could not be checked.
