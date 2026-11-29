# V7 Life Book: audit and roadmap

Reviewed with a sample chart (17 May 1990, 10:30, Lucknow) in English, Hindi and Hinglish, with and without events.

## 1. Verified correct (checked independently with Swiss Ephemeris)
- Moon longitude, ascendant (Cancer), nakshatra (Dhanishta) match an independent calculation.
- Vimshottari: Mars to Jul 1996, Rahu to Jul 2014, Jupiter to Jul 2030, Saturn to Jul 2049 match a hand calculation (balance at birth 6.157 years).
- Jupiter / Saturn sign changes (e.g. Saturn into Pisces Mar 2025) are right. Sade Sati phase mapping (12th / 1st / 2nd from Moon) is right.

## 2. Fixed in this build
| Problem found | Fix |
|---|---|
| Life Book crashed (HOUSE_EN / HOUSE_HI undefined) | defined |
| "This year looks like strongly indicated", "2026 looks like strongly indicated" (broken grammar, meaningless for a year) | year-specific phrases: supportive / steady / asks for patience |
| "Among your strengths is ..." | "Among your strengths: ..." |
| Moon was listed as a strength AND partnership as a care area, while Moon sits with Saturn and Rahu in the 7th | a planet that is debilitated or in the same sign as Saturn, Mars, Rahu or Ketu is not listed as a plain strength; a house cannot be both strength and care |
| Saturn / Mars / Rahu / Ketu in the 6th listed as a burden (classically they help there) | removed; malefics in own or exalted sign are not listed as burdens |
| Birth-time check said "already fitted well" even when confidence was low | honest wording when no clearly better time was found |
| All entered events were repeated in three overlapping life stages | each event appears once, in its own stage |
| Stage verdicts were one of 3 generic sentences | each stage now also lists the chart-supported periods for its own subject |
| "Exact turning-point years" were 120-day approximations | exact dasha-change months from the dasha table, plus what the new period is about |
| Mangal concern shown even for Mars in own / exalted sign or with Moon / Jupiter | softened in those cases |
| Entered marriage / child events ignored when the questionnaire was skipped | used to set married / has-children wording |
| (new) no way for a reader to judge the book | **fit check**: how many of your own events the chart supports, vs how many would match by pure chance |

Important lesson from the fit check: a looser test I first tried passed 87 to 99 percent of ALL dates, so it would have said "5 of 5 match" for any chart. The shipped test is strict (dasha lords AND Yogini or a Jupiter/Saturn transit). On the sample chart it gives 2 of 5 vs about 0.9 by chance, which is the honest answer.

## 3. Found, not changed (your decision)
1. Cover and footer carry a fixed name ("Shubham Kedia"). Fine if that is your brand.
2. Tone words ("strongly indicated", "a clear leaning") are not calibrated to how often they happen by chance. Calibrate them to base rates.
3. Windows are one sub-period long (1 to 2 months), which implies precision the method does not have. Show season-level ranges.
4. The year's helpful planet uses a simple method, not full Muntha / Varsheshwara.
5. Mangal dosha is checked from the lagna only; add Moon and Venus, and partial cancellations.
6. Sade Sati exists; Ashtama Shani, Kantaka Shani and the Saturn return are missing.
7. Career fields come from a generic mapping; they should come from the 10th lord, Amatyakaraka and D10.
8. The same remedy paragraph repeats in many chapters; write chapter-specific ones.
9. The last dasha is cut at age 80 and shown as ending (e.g. "Ketu ... May 2070"); say "continues".
10. Dasha year length (365.25), mean node, Lahiri only: offer options (true node, 360-day year, KP / Raman ayanamsa).

## 4. What more to show people (with classical basis)
1. Planet table: sign, house, nakshatra and pada, dignity, retrograde, combust, Navamsa sign.
2. Yogas, with their real conditions: Pancha Mahapurusha, Gajakesari, Raja and Dhana yogas, Neecha Bhanga. The vendored PyJHora already ships yoga and dosha message files.
3. The 12 houses: lord, where it sits, aspects, a short reading for each.
4. Full dasha table: all Mahadashas and Antardashas with dates, and the current plus next three Antardashas described through the actual house lordships (not generic planet text).
5. Saturn and Jupiter transit timeline for life, with Sade Sati dates (past and future). Easy to verify.
6. Ashtakavarga bindu scores for transit months (the code already computes SAV).
7. Varshaphal for the current year: Muntha, Varsheshwara, Mudda dasha.
8. Spouse and partner tendencies (7th lord, Upapada, Darakaraka), children (5th, Putrakaraka). Label these low-confidence.
9. Marriage matching (Ashtakoota, Mangal match) as an optional extra.
10. A "past years" verification page the reader ticks, which then switches off forward predictions for subjects that failed on the past.

## 5. Guardrails I recommend keeping
- No lifespan, death date or specific disease predictions. They cannot be validated, can harm, and some are legally risky.
- No fear-based doshas or paid-remedy upsell. Say clearly that Kaal Sarp and similar are disputed in the classical texts.
- Keep "fate" framed as tendencies (daiva) shaped by effort (purushakara).
- Keep the plain disclosure that this is computer-generated and not a consultation.
- Scientific caveat worth stating once in the book: controlled tests (e.g. Carlson, Nature 1985) found astrologers could not match charts to personality better than chance, so no version of this book can promise it matches a life.
