"""Short Terms, Refund policy and Contact pages (needed for Razorpay activation).
Bracketed items are placeholders the owner must fill in; nothing here is invented."""
PH = '<mark>[to be filled by owner]</mark>'
BIZ = f'{PH} (business / legal name)'
CSS = """:root{color-scheme:light dark;--ink:#1d1b2e;--mut:#5d5a72;--bg1:#f3efff;--bg2:#fff4ea;--card:rgba(255,255,255,.62);--bd:rgba(255,255,255,.75)}
@media(prefers-color-scheme:dark){:root{--ink:#f1eefc;--mut:#b3aecb;--bg1:#151327;--bg2:#211a2c;--card:rgba(40,36,66,.55);--bd:rgba(255,255,255,.14)}}
*{box-sizing:border-box}body{margin:0;font:16px/1.6 -apple-system,BlinkMacSystemFont,"SF Pro Text","Segoe UI",Inter,system-ui,sans-serif;color:var(--ink);
background:radial-gradient(1200px 600px at 10% -10%,#c9b8ff55,transparent),radial-gradient(900px 500px at 110% 10%,#ffc48a44,transparent),linear-gradient(160deg,var(--bg1),var(--bg2));min-height:100vh}
main{max-width:760px;margin:0 auto;padding:28px 18px 60px}nav{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:18px}
nav a{padding:7px 14px;border-radius:999px;background:var(--card);border:1px solid var(--bd);backdrop-filter:blur(20px) saturate(1.6);-webkit-backdrop-filter:blur(20px) saturate(1.6);color:inherit;text-decoration:none;font-weight:600;font-size:14px}
nav a.on{background:linear-gradient(135deg,#7b5cff,#ff8a3d);color:#fff;border-color:transparent}
.card{background:var(--card);border:1px solid var(--bd);border-radius:28px;padding:26px 24px;backdrop-filter:blur(28px) saturate(1.7);-webkit-backdrop-filter:blur(28px) saturate(1.7);box-shadow:0 20px 60px -20px rgba(40,20,90,.25)}
h1{font-size:30px;letter-spacing:-.02em;margin:0 0 4px}h2{font-size:18px;margin:22px 0 6px}p,li{color:var(--mut)}b{color:var(--ink)}
mark{background:#ffe08a;color:#3a2a00;border-radius:6px;padding:0 5px}.u{font-size:13px;color:var(--mut);margin-top:22px}"""
def page(slug, title, body):
    tabs = "".join(f'<a href="/{s}"{" class=on" if s == slug else ""}>{t}</a>' for s, t in
                   (("", "← KundaliV3"), ("terms", "Terms"), ("refund", "Refund policy"), ("contact", "Contact")))
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{title} · KundaliV3</title><style>{CSS}</style></head><body><main><nav>{tabs}</nav><div class="card"><h1>{title}</h1>{body}'
            f'<p class="u">Last updated: {PH}</p></div></main></body></html>')
TERMS = f"""<p>These terms apply to the KundaliV3 website (the “Service”), operated by {BIZ}.</p>
<h2>What you get</h2><p>A free short preview of a Vedic birth chart report. For <b>₹251 per report</b> you can unlock the full report, PDF download and audio for one set of birth details, in English, Hindi and Bilingual, for 24 hours on the device used to pay.</p>
<h2>Paying by UPI (manual verification)</h2><p>If you pay by UPI, you send the amount shown to our UPI ID and then submit the UPI reference number (UTR) and a screenshot of the payment. Each UPI payment is checked by hand against our UPI account before the full report unlocks, so the unlock is not instant. Usual verification time: {PH}. If a payment cannot be matched, the request is declined and the report stays locked. Approved UPI requests can be reopened on the same device for 30 days.</p>
<h2>Coupons</h2><p>Coupon codes give the discount shown at checkout, only while the coupon is active, unexpired and within any usage limit. One coupon per report. A coupon that makes the price ₹0 unlocks the report without payment. Coupons have no cash value.</p>
<h2>Nature of the report</h2><p>Astrology is a traditional guide, not a guarantee. The report is not medical, legal, financial or psychological advice. Please do not make important decisions on the report alone.</p>
<h2>Your data</h2><p>Birth details are processed in memory for each request and then discarded. We never store birth details, and they are not sent to any payment provider. For a UPI payment we store only what is needed to verify it: your name, a one-way fingerprint of the birth details (not the details themselves), the UTR, the payment screenshot, the optional phone or email, the amount and any coupon code. Screenshots are deleted 7 days after the payment is approved or declined; pending requests are deleted after 14 days and decided requests after 90 days. Card and other online payments, when offered, are processed by Razorpay under its own terms and privacy policy.</p>
<h2>Accuracy</h2><p>Calculations use PyJHora and the Swiss Ephemeris. Results depend on the accuracy of the birth time and place you enter.</p>
<h2>Liability</h2><p>To the extent allowed by law, the Service is provided “as is” and our liability is limited to the amount you paid for the report.</p>
<h2>Governing law</h2><p>These terms are governed by the laws of India. Courts at {PH} (city) have jurisdiction.</p>
<h2>Contact</h2><p>See the <a href="/contact">Contact</a> page.</p>"""
REFUND = f"""<p>This policy applies to purchases on KundaliV3, operated by {BIZ}.</p>
<h2>Digital product</h2><p>The full report is a digital product delivered immediately after payment.</p>
<h2>When we refund</h2><ul><li>You were charged but the full report did not unlock and we cannot fix it.</li><li>You were charged twice for the same report.</li><li>You paid by UPI, your payment is confirmed in our UPI account, but the request was declined by mistake.</li></ul>
<h2>UPI payments</h2><p>UPI payments are verified by hand. Until a UPI payment is approved, the report stays locked; a pending request is not a refusal. If your UPI request was declined but money left your account, contact us with the UTR so we can check it.</p>
<h2>How to ask</h2><p>Email {PH} within {PH} days of payment with the Razorpay payment id (it starts with <b>pay_</b>) or, for UPI, the 12-digit UTR. Please do not send birth details by email.</p>
<h2>Timing</h2><p>Approved refunds are made to the original payment method within {PH} working days. Your bank may take longer to show it.</p>
<h2>Cancellations</h2><p>Because the report is delivered at once, orders cannot be cancelled after payment, except as above.</p>"""
CONTACT = f"""<p>For payments, refunds or questions about KundaliV3:</p><ul>
<li><b>Business name:</b> {PH}</li><li><b>Registered address:</b> {PH}</li><li><b>Email:</b> {PH}</li><li><b>Phone:</b> {PH}</li><li><b>Support hours:</b> {PH}</li></ul>
<p>When writing about a payment, include only the Razorpay payment id or the UPI UTR. Please do not send birth details.</p>"""
PAGES = {"terms": ("Terms of use", TERMS), "refund": ("Refund policy", REFUND), "contact": ("Contact us", CONTACT)}
