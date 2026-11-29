# KundaliV3 package review, and V7 compared with other astrology apps and astrologers

Reviewed: kundaliv3-code-v7-upgraded.zip (which already contains the Hard Times chapter and my earlier fixes).
Method: every automated test that can run here (about 900 checks), a 10-chart x 2-language x 2-product stress run,
and a line-by-line read of the V7 output. V2 to V5 were tested and built for all 10 charts, but their text was NOT read line by line.

## 1. Bugs found and fixed in this round
| # | Problem | Who it hit | Fix |
|---|---|---|---|
| 1 | The V6 Complete Collection (V2 to V5 inside it) crashed with a server error for anyone born 55 or more years ago (Yogini table assumed the current period was in the first 12) | Elderly customers, born 1947 or earlier | Table now always includes the running period (heads_v3.py, v3orig/heads_v3.py) |
| 2 | Same report crashed a second time for anyone with more than four Sade Sati cycles (names list had 4 entries) | Born before about 1960 | Names extended, with a safe fallback |
| 3 | Terms of Use and the "per report" line still listed the OLD five prices (V2 499, V3 351, V4+V5 599, V6 299) while checkout charges V6 599 and V7 699 | Every buyer; a legal risk | legal.py rewritten to the two-product catalogue (please have your lawyer read it) |
| 4 | Home page showed a stale Rs 351 price placeholder | Every visitor | Now 599 |
| 5 | Impossible birth dates (1850, year 2999, 30 Feb) went deep into the engine | Any user | Clear 422 error: before 1900, in the future, not a real date |
| 6 | "Practice 1 Moon, Practice 2 Jupiter, Practice 3 Moon": the same practice printed twice | Many V7 readers | Three different planets, always |
| 7 | Cover said "the birth time was checked" even when no better time was found | V7 readers with events | Cover now says what happened and to read dates loosely |
| 8 | English method note lost the "tendencies of fate shaped by effort" wording that the Hindi still had (and your own audit test checks) | V7 | Restored |
| 9 | Python warned about an invalid escape in the PDF helper (becomes an error in a future Python) | Deploys | Fixed, and the JS regex verified |
| 10 | tests/test_version_pricing.py still expects the old five products, so it stops partway | Developers | New tests/test_catalogue.py covers the two-product catalogue; the old file needs retiring |

New tests: tests/test_old_births_and_inputs.py (17 checks) and tests/test_catalogue.py (24 checks).

## 2. Open items from the first review: status
| Item | Status |
|---|---|
| "Marriage or a serious partnership" shown to married readers | Done: married readers (questionnaire or an entered marriage) now see "your marriage or partner" |
| Yoga rows printed the classical rule | Done: plain, cautious meanings (English and Hindi) for every yoga checked; the rule is kept internally |
| Lucky numbers and numerology sat next to the timing work | Done: separate heading, "Optional traditional cues", with a note that they are not part of the timing analysis |
| Stale tests/test_version_pricing.py (old five products) | Retired to tests/test_version_pricing.OLD_FIVE_PRODUCTS.txt; replaced by test_catalogue.py |
| Per-instance rate limiter | Cannot be fixed in code on serverless: see DEPLOY_CHECKLIST.md (Vercel Firewall rules) |
| V6 Complete Collection is about 800 KB of HTML | Not changed (needs a design decision: tabs per old version) |
| V2 to V5 text not read line by line | Not done |
| Tests needing Chrome, git or your own server (v4/v5 detailed, shipped_no_refs, sheet_toggle) | Not runnable here |

## 3. V7 compared with ten astrology apps and tools
Sources for the app landscape: India "best astrology app" round-ups (several are paid brand content, so they are used only to see which products exist and what each is known for), and the vendor pages. Where I describe a feature from general knowledge and not from a source, treat it as "as far as I know".

| Product | What it is best known for | What V7 has that it lacks | What it has that V7 lacks |
|---|---|---|---|
| AstroSage | Engineering-first Kundli tools, divisional charts, dasha analysis, Panchang, large reports | A single readable life book; honesty checks (fit vs chance, birth-time sensitivity); Hard Times chapter | Far more charts and tools, daily content, apps, many languages, consultations |
| Astrotalk | Live chat and call marketplace, written reports | One-time book with no per-minute billing; no upsell | Real people on demand; huge reach |
| Astroyogi | Vetted senior astrologers on call, chat, video | Same | Human consultation, brand trust |
| InstaAstro | Fast consultations, Kundli matching | Same | Consultations, daily use |
| Clickastro | Detailed paid Kundli reports, matching | Birth-time rectification from your own events; calibrated wording | Established report catalogue |
| GaneshaSpeaks | Reports plus consultations | Same | Consultations, content ecosystem |
| Co-Star | Western (tropical) social astrology, daily notes, no astrologer chat | Jyotish depth (dashas, nakshatras) | Slick app, daily habit, social features |
| Jagannatha Hora (free desktop) | Practitioner-grade Vedic software: shodashavarga, Ashtakavarga, aspect and bhava-chalit tables, many dasha systems | An actual readable report for a non-expert | Depth and breadth of calculation, Jaimini, Prashna, many ayanamsas |
| Parashara's Light (paid desktop) | Commercial pro software and worksheets | Same | Professional breadth |
| Astro-Seek (web) | Free charts, synastry, tools | Written life book | Free tools and variety |

Where V7 genuinely stands out: it is the only one here that (a) checks the book against your own life events and tells you how that compares with chance, (b) shows how many minutes of birth-time error would change your chart, (c) has a calm Hard Times chapter that predicts nothing bad, (d) ties tone words to measured base rates, (e) is bilingual (Hindi, English, Hinglish) in one book.
Where it is behind: no live human astrologer, no daily or push content, no native mobile app, no "ask a question" chat, fewer divisional charts and dasha systems than the professional tools, and fewer languages.

## 4. V7 compared with ten widely cited astrologers (a method benchmark, not a ranking)
There is no objective "top 10 astrologers in the world". The Indian "top astrologers" lists I found are paid brand content, so I did not rank anyone. These are ten names widely cited as teachers or authors, and the methods they are known for:

| Practitioner | Known for (documented) | V7 today |
|---|---|---|
| B.V. Raman (1912 to 1998) | Popularised Vedic astrology in English; Ashtakavarga system of prediction, Graha and Bhava Balas, "300 Important Combinations"; edited The Astrological Magazine for 62 years | Ashtakavarga (SAV) and strength tables: yes. Yoga list: partial |
| K.N. Rao | Research on Jaimini Chara Dasha, Karakamsha and Mandook dasha; spoke against myths such as Kala Sarpa and Mangal dosha | Chara dasha as a check: yes. Karakamsha, Mandook: no. Mangal dosha softened when cancelled; Kala Sarpa not used as a fear |
| Sanjay Rath | Jaimini Upadesa Sutras, BPHS, Narayana dasa, Vedic remedies, timing of events | Narayana dasa: no. Remedies: simple, no purchase |
| K.S. Krishnamurti | Founder of the KP (sub-lord) system | KP houses used quietly as a help; no full sub-lord reading |
| P.V.R. Narasimha Rao | Engineer; "Vedic Astrology: An Integrated Approach"; the Jagannatha Hora software | Integrated approach: partly (several dasha systems and transits together) |
| David Frawley | Brought Jyotish to Western readers ("Astrology of the Seers") | Plain-language style: yes |
| Hart de Fouw and Robert Svoboda | "Light on Life", a standard introduction | Same |
| Dennis Harness | "The Nakshatras" | Nakshatra shown; limited nakshatra reading |
| Parashara and Jaimini (classical sources) | BPHS and Jaimini Sutras that the above teach from | Foundations used |
| A good consulting astrologer | Asks you about your past first, then adjusts | Past-years check and fit-vs-chance mimic this |

Honest takeaway: V7 covers the core toolkit a good Parashari practitioner uses (Vimshottari, Yogini and Chara dasha, transits, Ashtakavarga, Varshaphal, rectification, yogas) and adds something most practitioners do not: it measures itself against the person's life. What it lacks is the dialogue (a real person asking follow-up questions), Jaimini and Narayana depth, full KP, and a full set of divisional charts.
Please also remember the scientific caveat that is already printed in the book: in controlled tests (for example Carlson, Nature 1985) astrologers could not match charts to personality better than chance. No app and no astrologer on these lists has shown otherwise, so none of this comparison says which one is more "correct", only which is more complete, more honest, or more useful.

## 5. What I would build next (ordered by value)
1. Plain-language yoga meanings, and "already married" wording (section 2, items 2 and 3).
2. A "change alert" calendar: an .ics (already there) plus optional email or WhatsApp reminders when a sub-period changes. This is the daily-habit feature the big apps use, without needing a daily horoscope.
3. An "ask a question" box that answers only from the reader's own chart facts and your wording rules, with the same guardrails as the Hard Times chapter.
4. Jaimini layer: Chara dasha sign-by-sign reading, Karakamsha, Arudha pada. Largest accuracy-in-method gap versus the practitioners above.
5. Divisional charts D2 to D60 as an appendix table, so professionals can check your numbers against JHora.
6. More languages (Tamil, Telugu, Bengali, Marathi, Gujarati, Kannada), since the Indian apps compete on this.
7. A backtest harness: 50 to 100 real charts with known dates, to measure hit rate against chance and tune the weights. Without this, no accuracy claim can be made.
8. Privacy review under India's data protection law and a lawyer read of the Terms.
