# kundali.lifebook – licence notes

* Astronomical and jyotish calculations use **PyJHora** (vendored, pruned copy in `vendor/jhora`,
  upstream https://github.com/naturalstupid/PyJHora), licensed **AGPL-3.0**, and the **Swiss Ephemeris**
  via `pyswisseph` (AGPL-3.0 / Swiss Ephemeris licence).
* Because the app is offered over a network, its complete source is available from the running
  app at `/api/source`. The vendored PyJHora copy is unmodified apart from removed files
  (images, tests, UI, sample data and unused language packs).
* Privacy: birth details are never stored (no logs of request bodies, no customer cookies, no analytics). For manual UPI payments only, a private Vercel Blob store keeps the name, a keyed one-way hash of the birth input, UTR, amount, coupon, optional contact and screenshot (screenshots deleted 7 days after decision; pending requests after 14 days; decided after 90 days), plus coupon definitions and use counters.
  Birth details are processed in memory for one request and then discarded.
