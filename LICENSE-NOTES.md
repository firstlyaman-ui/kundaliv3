# KundaliV3 – licence notes

* Astronomical and jyotish calculations use **PyJHora** (vendored, pruned copy in `vendor/jhora`,
  upstream https://github.com/naturalstupid/PyJHora), licensed **AGPL-3.0**, and the **Swiss Ephemeris**
  via `pyswisseph` (AGPL-3.0 / Swiss Ephemeris licence).
* Because the app is offered over a network, its complete source is available from the running
  app at `/api/source`. The vendored PyJHora copy is unmodified apart from removed files
  (images, tests, UI, sample data and unused language packs).
* Privacy: the app keeps no database, no logs of request bodies, no cookies and no analytics.
  Birth details are processed in memory for one request and then discarded.
