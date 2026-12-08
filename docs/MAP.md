# kundali.lifebook — map of everything (8 Dec 2026)

Live site: https://kundaliv3.vercel.app · Vercel project `kundaliv3` · one FastAPI function (`app.py`), Python 3.13.
All numbers below are measured from the code and from a rendered sample (Rohit Agarwal, 14 May 1990, 10:30, New Delhi), not estimated.

---

## 1. Website map

```
kundaliv3.vercel.app
│
├─ /  (web/index.html, 1,113 lines, one page)
│   ├─ Top bar: logo · test-mode pill · light/dark theme button
│   ├─ Hero: "Your full janma patrika, in the language you read." + trust lines (Swiss Ephemeris, no fear, no paid question packs)
│   ├─ Birth-details form
│   │   ├─ Saved profiles (this browser): use / rename / delete / clear
│   │   ├─ Unlocked reports on this device
│   │   ├─ Name · gender · date · time · "time is from a record" tick
│   │   ├─ "Not sure of the birth time?" → Birth-time check dialog (7 questions + life events → suggests a time window)
│   │   ├─ Place search (suggestions) or manual lat / lon / time zone
│   │   ├─ Partner (optional) → Ashtakoota 36-point matching + manglik check
│   │   ├─ Language: English · हिंदी · Hinglish · Bilingual
│   │   ├─ Product: Complete Kundali (v6, ₹599) · Life Book (v7, ₹699)
│   │   └─ Life Book extras: past life events, job / marital / siblings / kids / health answers, advanced (ayanamsa, node, year)
│   ├─ Feature strip · site disclaimer · loader
│   ├─ Report sheet (full-screen): free preview → blurred list of locked sections → Unlock · Listen (audio) · PDF
│   └─ Pay sheet: product · coupon · consent · UPI QR / UPI app link · UTR + screenshot upload → wait for admin approval
│       (Razorpay code present, switched off in production; production runs manual UPI)
│
├─ API
│   ├─ /api/report  (HTML; preview unless unlocked)      ├─ /api/pdf (server PDF only where Chrome exists → 501 on Vercel, browser prints)
│   ├─ /api/birthtime/questions · /api/birthtime/check    ├─ /api/tts (audio)
│   ├─ /api/v7/feedback · /api/v7/calendar                ├─ /api/health · /api/source · /licence
│   ├─ /api/pay/config · order · verify · demo · webhook  (Razorpay path)
│   ├─ /api/upi/quote · qr.svg · request · status         (manual UPI path)
│   ├─ /api/coupon/check · /api/coupon/free
│   └─ /api/cron/cleanup  (daily 21:30 UTC, vercel.json)
│
└─ /admin  (password + IP allow-list): login · approve/decline UPI payments · payment screenshots · audit log · coupons
```

Storage: unlock grants are signed tokens kept in the buyer's browser (24-hour expiry); UPI requests, coupons and audit log live in `upi.py`'s store. No birth details are stored on the server.

---

## 2. Code map

```
app.py (1,025)          routes, input checks, preview/lock, Hinglish conversion, PDF hydration
pay.py (138) · upi.py (722) · legal.py   payments, coupons, admin store, legal text
kundali/
├─ engine.py / compute.py / analysis.py   Swiss Ephemeris maths (Lahiri, whole-sign, mean node)
├─ birthtime.py (304)                     birth-time check
├─ varga_read.py (127)                    D2–D60 readings (added last week)
├─ report.py (429) + heads.py + interp/   "classic" Janma Patrika           ┐
├─ classic/  (≈3,400 lines)               a second copy of the above         │  DUPLICATED CODE:
├─ plain/report_plain.py (911)            plain-language report              │  6 files byte-identical,
├─ detail/report_full.py (1,111)          detailed report ("Part B")         │  ~10 more near-identical
├─ detail/report_detail.py (995)          older detailed report              │
├─ book/report_book.py (329)              31-chapter book                    ┘
├─ combined/merge.py (617)   v6 = classic + plain + detail + book stitched into 5 tabs by regex
└─ v7/ (≈4,800 lines)        Life Book: lifebook.py, report_v7.py, tech.py, authentic.py, extra.py, hardtimes.py, appendix.py
vendor/jhora/            third-party Jyotish library (AGPL) used for shadbala, jaimini, KP, etc.
web/v6/full.js, engine.js  a JavaScript re-render of part of v6 in the browser
tests/ (22 scripts)       all pass today (golden hashes for classic/plain)
```

**The root problem:** the Complete Kundali is not one report. It is **four older reports glued together** (classic, plain, detail, book), then de-duplicated after the fact with text matching. Every topic is written 3–4 times by different generators, so the wording, depth and even emphasis differ between copies.

---

## 3. Report map (measured)

### Complete Kundali (v6, ₹599)
| Measure | Value |
|---|---|
| PDF pages (EN / HI / Hinglish / Bilingual) | 118 / 101 / 121 / 237 |
| Words (EN, server part only) | 36,561 |
| Headings | 227 · tables 96 · charts 42 |
| Same topic written again | marriage 3×, career 4×, money 4×, children 4×, health 3×, remedies 5×, gemstones 4×, sade sati 6×, "next 5 years" 4×, conclusion 3×, nature/personality 7×, birth details 4× |

Structure today: Contents → At a glance → **Part 1** plain summary (15 sections) → **Part 2** Janma Patrika: 11 chart/table sections + 43 reading sections (2.1–2.43) + 10 technical tables → **Part 3** detailed report (10 sections) → 31 book chapters (mostly replaced by "appears earlier" stubs) → T1–T15 stub tables.

### Life Book (v7, ₹699)
| Measure | Value |
|---|---|
| Words (EN) | 9,890 · headings 105 · tables 20 |
| Structure | First page → birth check → 1-page summary → Who you are → Story so far → This chapter → When times are hard → Years ahead → Work & money → Love → Family → Health → Home → Travel → Inner peace → Favourable months → Practices → What felt true → Past-years check → **17 appendix tables** (shadbala, avasthas, jaimini, KP, shodashvarga, varshaphal…) → How this book was written |
| Problems | Every chapter ends with the same 3 boxes ("What may help / careful with / a simple practice"), short and generic; the appendix is full of jargon a suffering reader never needs; health gets 94 words; no numerology; soft wording ("may", "could") hides real difficulty. |

### Style audit (computed in a real browser)
| | Complete Kundali | Life Book | Website |
|---|---|---|---|
| Different font sizes in use | **51** | 12 | 17 |
| Different text colours | **42** | 12 | 6 |
| Text elements under 12 px | **3,109** (39%) | 4 | 3 |
| Text below WCAG 4.5:1 contrast | **230** (orange "Suggestion:" labels, 2.99:1) | 0 | 3 real (muted 3.3:1, test pill 3.5:1) |
| Font families | 5 (Mukta, Noto Sans, Noto Serif, Noto Serif Devanagari, Martel) | 3 | 3 (Bricolage Grotesque, Fraunces, Noto Sans Devanagari) |

The reports and the website do not share one design system: different fonts, different colours, different type scales.

---

## 4. What leading reports offer (research)
- Paid automated kundali reports in India are sold on page count (OnlineJyotish 400+ pages for ₹499; Astro Arun Pandit "250+ pages" from ₹299). Public reviews of these complain the long reports feel **impersonal, generic and give no direction** — length is not value.
- Common contents: basic chart data, planets, 12 houses, divisional charts, life areas (personality, career, marriage, health, finance, education), dasha + transit timing (some give a 120-year dasha line and 10-year transits), doshas, remedies, gemstone guidance (wear / avoid / substitute).
- Numerology reports add: birth number (mulank), life path (bhagyank), name number (Chaldean, the system used in India), soul urge, personality number, personal year / month, lucky numbers, karmic lessons.
- Our edge to build on: the same birth details always give the same report (no AI randomness), proper Swiss Ephemeris maths, and short readable text — sell **clarity**, not pages.

Sources: astrosight.ai/kundli/personalized-kundali-report · astroarunpandit.org/premium-kundli-report · onlinejyotish.com paid janmakundali · kundligpt.com/reports/full-kundli · ca.trustpilot.com/review/astroarunpandit.com · dev.to/vedicarpit (why astrology apps feel generic) · roxyapi.com numerology sample · developers.divineapi.com numerology core numbers.

---

## 5. Proposed new design

### 5.1 One reading engine, three books
Replace the four glued generators with **one engine** that turns the chart into a list of *findings*. Each finding has: life area · plain statement · how strong (strong / moderate / weak) · good, hard or mixed · when it is active (dasha / transit dates) · the classical reason (kept for the appendix, hidden from plain books) · what to do.
All three reports read the same findings, so they can never contradict each other, and **each topic is written exactly once per report**.

| | **Complete Kundali** (₹599) | **Life Book** (₹699) | **The Life Diary** (new) |
|---|---|---|---|
| Reader | wants the full chart and the full reading | going through a hard time, wants answers and a way through | wants to understand everything the chart says, in plain words |
| Charts / jargon | yes — but once, in one compact chart section + appendix | none, except the birth chart once and a term only where unavoidable (explained in the same line) | none |
| Core | every life area, yogas/doshas, full dasha timeline, divisional readings, numerology, technical tables | *What is happening now and why · how long it lasts · what to do this month / this year · what is coming next · honest answers on money, job, marriage, health, family, legal, debt* | a narrative of the whole life: childhood → education → work → marriage → family → middle years → later years, plus every life area, year-by-year for the next 10 years |
| Target length (EN) | 40–50 pages (from 118) | 20–25 pages | 30–40 pages |

**Life Book vs Life Diary must not overlap:** Life Book = *now and next, what to do* (problem-first, action-first). Life Diary = *the whole story of the life*, every area explained, past to old age. Life Diary does not repeat the coping toolkit; Life Book does not retell the whole life.

### 5.2 Writing rules (all three books)
- No sugar-coating: a difficult placement is stated as difficult, with how hard (mild / real / serious), which years, and what it affects. No fear words, no "you will die / divorce" certainties, no paid-remedy pressure.
- Plain words first; a classical term only in brackets after the plain one, at most once per section.
- Every claim gives its timing where the chart gives one ("strongest 2027–2029").
- Health: indications and care, never diagnosis; legal/medical/financial disclaimers kept.
- Same output for the same birth details (deterministic, no AI text).

### 5.3 Additions
- **Numerology chapter** in all three: mulank, bhagyank, Chaldean name number (with spelling check), personal year 2027–2036, lucky numbers/days, how numbers agree or disagree with the kundali.
- **Life Book**: "Your hard period at a glance" card (start, peak, end date); month-by-month plan for the next 12 months; questions-and-answers per problem (job loss, debt, marriage delay, conflict, illness worry, children, legal case, foreign settlement).
- **Life Diary**: year-by-year diary for the next 10 years; age-wise life chapters.
- **All**: printable 1-page summary; dates exportable to calendar (exists for v7, extend); audio for every report.
- **Website**: report-comparison table, a free 1-page sample of each book, clearer price cards, Hindi-first option on the form.

### 5.4 Design system (reports + website share it)
- 2 font families only: **Noto Sans / Noto Sans Devanagari** for text, **Noto Serif / Noto Serif Devanagari** for headings (matched Latin + Devanagari, free, already loaded in reports).
- Type scale of 6 sizes (print): 9.5 pt captions · 11 pt body · 13 pt h3 · 16 pt h2 · 22 pt h1 · 32 pt cover. Body text never under 11 pt; tables never under 9.5 pt.
- 8 colours: ink, muted ink (≥ 4.5:1), paper, card, maroon accent, gold, and one good / one caution tint, all checked for 4.5:1 contrast. Replace the orange "Suggestion" label (2.99:1).
- Website: same tokens, light/dark, mobile-first, 44 px touch targets, no new framework needed (the page is static HTML + a FastAPI backend; a React/Next rewrite would add weight without helping the customer).

### 5.5 Phases
1. **Engine** — findings model + numerology; tests that compare findings with today's interpretations so no chart facts are lost.
2. **Life Book** rewrite (problem-first, no jargon).
3. **The Life Diary** (new product, new price, pay/admin/coupon support).
4. **Complete Kundali** rewrite (one pass per topic, compact charts, appendix).
5. **Design system** applied to the 3 reports and the website; style audit must show ≤ 8 sizes, 0 low-contrast text, 0 body text under 11 pt.
6. Four languages × three books checked; page counts; full tests; preview → your OK → production.
Old v6/v7 stay live until each new book passes its checks, so customers are never without a working report.
