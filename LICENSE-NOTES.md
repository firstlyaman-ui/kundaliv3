# kundali.lifebook – licence notes

* Astronomical and jyotish calculations use **PyJHora** (vendored, pruned copy in `vendor/jhora`,
  upstream https://github.com/naturalstupid/PyJHora), licensed **AGPL-3.0**, and the **Swiss Ephemeris**
  via `pyswisseph` (AGPL-3.0 / Swiss Ephemeris licence).
* Because the app is offered over a network, its complete source is available from the running
  app at `/api/source`. The vendored PyJHora copy is unmodified apart from removed files
  (images, tests, UI, sample data and unused language packs).
* Privacy: birth details are processed in memory on the server. Profiles and paid report inputs can be kept in the user's browser. For manual UPI payments, a private Vercel Blob store keeps the name, a keyed one-way hash of the birth input, UTR, amount, coupon, optional contact and screenshot (screenshots deleted 7 days after decision; pending requests after 14 days; decided after 90 days), plus coupon definitions and use counters.
* Life Book feedback is optional. Saved matches and misses include event types, years and optional months scoped to a verified paid Life Book entitlement and keyed chart identifier. Deterministic free-coupon unlocks do not persist feedback on the server. Legacy chart-only feedback is no longer reloaded and expires in scheduled cleanup. Feedback expires after 90 days. The user can clear the ticks and save to remove their current entitlement record.
