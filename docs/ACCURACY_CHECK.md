# Birth-chart accuracy check (December 2026)

Five test births were run through our engine and compared with popular kundli websites, astrology software and NASA's ephemeris. The births were picked to include hard cases.

| Chart | Birth | Why it is hard |
|---|---|---|
| A | Delhi, 14 May 1990, 10:30 | baseline |
| B | Kolkata, 1 Jun 1943, 10:00 | war time (UTC+6:30) |
| C | London, 1 Jun 1985, 08:00 | British Summer Time; rising degree only 1.09° from the Gemini/Cancer line |
| D | Sydney, 10 Jan 2000, 09:00 | Australian summer time; Moon 0.017° from the Capricorn/Aquarius line |
| E | Hyderabad, 9 Mar 1975, 23:59 | one minute before midnight |

## Results

″ = arc-second (1/3600 of a degree). "Same signs" covers the rising sign, the Moon sign and the Sun-to-Saturn signs.

| Source | Charts | Planets vs ours (worst) | Rising degree vs ours (worst) | Same signs, birth star and quarter? | Starting life period (dasha) |
|---|---|---|---|---|---|
| NASA JPL Horizons (scientific reference) | 5 | 1.2″ | 14″ (first-principles formula) | yes | — |
| Swiss Ephemeris on astro.com (software) | 5 | 1.3″ | 0.2″ | yes | — |
| Jagannatha Hora (PyJHora 5.0.6) (software) | 5 | 57″ | 0.2″ | yes | same lord; dates identical to the day |
| Astrotalk | 5 | 1.1″ | 22″ at their coordinates | yes* | — |
| Drik Panchang | 5 | 39″ | 0.1–0.33° in 4 charts | yes | — |
| AstroSage (exact coordinates and time zone entered) | 5 | 220″ (0.06°) | 63″ | yes | same lord; dates within ~3 days |
| Prokerala | 5 | (shows signs only) | (sign only) | yes | same lord; dates within ~4 days |
| Astroyogi | 5 | 17″ (A, D, E) | their coordinates | A, D, E yes; **B and C wrong on their side** | B dates off by months |

\* For London, Astrotalk's city search returned Londonderry, a village 300 km to the north. At that latitude the rising sign really is Cancer; recomputing ours at their coordinates agrees within 22″.

### What the differences mean
- **Our planets match NASA JPL to about one arc-second.** Differences with the websites come from their own ephemeris or ayanamsa settings. None of them changes a sign, a birth star or a quarter.
- **Astroyogi errors:**
  - For London it treated 08:00 as Indian time, which gives a different chart (Aries rising, Moon in Swati).
  - For Kolkata in 1943 it used about UTC+5:55 instead of the war-time UTC+6:30, which puts the rising degree 7.5° off.
  - Our app handles both cases correctly.
- **Drik Panchang's rising degree** is 0.1–0.33° off from ours, the reference software and NASA, even when given the same city. Planets agree, so this is a Drik-side difference in coordinates or method. No sign changed.
- **Life-period dates** vary by a few days between programs because of the year length used. Ours uses the true sidereal solar year, which is Jagannatha Hora's standard and matches PyJHora to the day.
- **Rahu/Ketu:** we use the mean node, as AstroSage, Astrotalk and Swiss Ephemeris do by default. PyJHora and Drik default to the true node, which can be up to about 1.5° away.

## Not compared, and why
- ClickAstro: asks for an email address and phone number before showing a chart.
- Future Point (Leostar): requires a mobile number.
- MyPandit: the free kundli link goes to a paid page.
- GaneshaSpeaks: no free kundli form on the page.
- Astro-Seek: Cloudflare bot check.
- mPanchang: the form did not return a chart under automation.
- Astrolog (software): building and running downloaded source was blocked by the session's safety check.
- Maitreya (software): its GitHub repository was not available to this session.
- VedAstro API: down (HTTP 502).

## Features added after comparing the sites' reports
The five sites show these in their reports; the Complete Kundali now has them too:
- Jaimini chara karakas (atmakaraka … darakaraka). Shown by AstroSage and Astrotalk; matches AstroSage for chart A.
- Baladi planet state (bala, kumara, yuva, vriddha, mrita). Shown by AstroSage and Astrotalk; matches both for chart A.
- The dasha running today to five levels (sookshma and prana). Shown by Astroyogi and AstroSage.
- Favourable points from the ascendant lord and Moon-sign lord (day, number, colour, metal, deity). Shown by Astroyogi and AstroSage; labelled as traditional, for information only.
