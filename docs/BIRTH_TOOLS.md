# Baby names and gemstone guide

Version 1 · Reviewed 12 December 2026

Both tools need the date, local time and selected birthplace. The web form uses the
Lahiri calculation with the selected coordinates and time zone. If the local time
occurred twice, choose the right occurrence. The optional API calculation settings
must match the report for a comparison. A time correction in a report can change
the result. Use the final corrected time or read the report snapshot directly.

| Web page | POST endpoint | Local MCP tool |
| --- | --- | --- |
| /tools#names | /api/birth-tools/names | get_baby_names(snapshot_id) |
| /tools#gems | /api/birth-tools/gems | get_gemstone(snapshot_id) |

The web and MCP tools share the fixed tables in `kundali/birth_tools.py`. Identical
chart facts and rule versions give the same results, including name order. Neither
tool uses today's date, random sampling, a language model or live reference queries.
Place search sends the typed city to Open-Meteo. The calculations do not need a
name, gender or account. The local reader uses the selected chart without geocoding.
An AI client may word its own explanation differently from the returned data.

## Baby names

The Moon's nakshatra and pada identify one of 108 starting sounds, consistent with
the report's Avakahada table. Devanagari distinguishes sounds that look alike in
simplified Roman spelling. Two curated names appear in both scripts. For rare sounds
with few examples, the original syllable remains visible and a separate alternative
labels the examples. Naming customs and transliterations differ between families.

## Gemstone guide

This is a traditional association with the lord of the rising sign (Lagna). Many
authors describe several stones and recommend reviewing an entire chart before
making a personal choice. The tool only identifies the ruler's stone. It does not
assess individual suitability, promise a benefit or advise buying or wearing a gem.
The references are astrology and commercial publications. Agreement on this
convention supplies no scientific evidence of health, financial or predictive effects.

| Rising sign | Ruler | Traditional stone |
| --- | --- | --- |
| Aries, Scorpio | Mars | Red coral |
| Taurus, Libra | Venus | Diamond |
| Gemini, Virgo | Mercury | Emerald |
| Cancer | Moon | Pearl |
| Leo | Sun | Ruby |
| Sagittarius, Pisces | Jupiter | Yellow sapphire |
| Capricorn, Aquarius | Saturn | Blue sapphire |

### What each source supports

1. [AstroSage](https://www.astrosage.com/gemstones/) lists the ruler and multiple options for each ascendant. Only the ruler's stone is used.
2. [Gemstoneuniverse](https://www.gemstoneuniverse.com/luckygemsascendant.html) lists each Lagna, ruler and gem directly. Natural pearl is displayed as pearl.
3. [Indastro](https://www.indastro.com/astrology-articles/relationship-between-vedic-astrology-gemstones.html) corroborates zodiac sign, ruler and stone correspondences. It does not establish that Lagna alone determines suitability.
4. [Rudra Centre](https://www.rudraksha-ratna.com/articles/navratna-gemstones) corroborates the Navratna planet and stone pairs only.

The four reviewed tables are stored separately. The lookup requires three to seven
distinct publishers supporting the same association. Any conflicting entry or too few
sources suppresses the suggestion. An ascendant within one arcminute of a sign
boundary triggers a birth-time warning. The review date refers to the tables in
this release. A publisher may change a page later.

## Recheck after changes

Review edits to the tables against the linked pages, update the review date for any
new source review, and increment the affected result version for changed rules.
Run `python tests/test_birth_tools.py` in the app environment and
`python integrations/kundali_mcp/verify.py` in the MCP environment. For the sample
Delhi chart at 16:20 IST on 1 January 2000, expect Swati pada 4, ता (Ta), Tara and
Tarak, and Gemini rising with Mercury and emerald.
