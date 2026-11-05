"""Short Terms, Refund policy and Contact pages (needed for Razorpay activation).
Bracketed items are placeholders the owner must fill in; nothing here is invented."""
PH = '<mark>[to be filled by owner]</mark>'
BIZ = f'{PH} (business / legal name)'
CSS = """:root{color-scheme:light dark;--ink:#1C1A16;--mut:#6E665A;--paper:#F5EFE4;--paper2:#EDE4D3;--card:#FFFBF4;--bd:rgba(28,26,22,.12);--acc:#D9542B;--shadow:0 1px 0 rgba(28,26,22,.06),0 10px 30px -12px rgba(60,40,10,.22);--serif:"Fraunces",Georgia,serif;--sans:"Bricolage Grotesque",system-ui,sans-serif}
@media(prefers-color-scheme:dark){:root{--ink:#F2EBDD;--mut:#A39A8A;--paper:#13120F;--paper2:#1A1916;--card:#211F1B;--bd:rgba(242,235,221,.1);--acc:#F0764A;--shadow:0 1px 0 rgba(0,0,0,.3),0 14px 34px -14px rgba(0,0,0,.7)}}
*{box-sizing:border-box}body{margin:0;font:16px/1.6 var(--sans);color:var(--ink);
background:var(--paper);background-image:radial-gradient(1200px 500px at 85% -10%,color-mix(in oklab,var(--acc) 12%,transparent),transparent 60%);min-height:100vh}
main{max-width:760px;margin:0 auto;padding:28px 18px 60px}nav{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:18px}
nav a{padding:7px 14px;border-radius:999px;background:var(--card);border:1px solid var(--bd);color:inherit;text-decoration:none;font-weight:600;font-size:14px}
nav a.on{background:var(--acc);color:#fff;border-color:transparent}
.card{background:var(--card);border:1px solid var(--bd);border-radius:20px;padding:26px 24px;box-shadow:var(--shadow)}
h1{font:600 30px/1.15 var(--serif);letter-spacing:-.02em;margin:0 0 4px}h2{font:600 18px var(--serif);margin:22px 0 6px}p,li{color:var(--mut)}b{color:var(--ink)}
mark{background:#F6E3BE;color:#8A5A0E;border-radius:6px;padding:0 5px}.u{font-size:13px;color:var(--mut);margin-top:22px}
"""
UPDATED = "3 November 2026"
import os, html as _html
from pathlib import Path as _Path
GSTIN = os.environ.get("GSTIN", "").strip()          # shown only if the owner is GST-registered and sets it
def page(slug, title, body, noindex=False):
    tabs = "".join(f'<a href="/{s}"{" class=on" if s == slug else ""}>{t}</a>' for s, t in
                   (("", "← KundaliV3"), ("terms", "Terms"), ("privacy", "Privacy"), ("refund", "Refund policy"), ("contact", "Contact")))
    robots = '<meta name="robots" content="noindex,nofollow">' if noindex else ''
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{robots}'
            f'<title>{title} · KundaliV3</title><style>{CSS}</style></head><body><main><nav>{tabs}</nav><div class="card"><h1>{title}</h1>'
            f'<p class="u" style="margin-top:0">Last updated: {UPDATED}</p>{body}</div>'
            f'<p class="u" style="text-align:center">© Shubham Kedia. All rights reserved (report text and design). · <a href="/licence">Open-source licence</a></p></main></body></html>')
SERVICE = "KundaliV3 (report by Shubham Kedia)"
PRICE_LINE = ("<b>₹251 per report</b> (Indian Rupees). This is the total price you pay: it includes all applicable taxes and charges, and there are no extra fees."
              + (f" GSTIN: {_html.escape(GSTIN)}." if GSTIN else ""))
GRIEVANCE = f"""<h2 id="grievance">Grievance Officer</h2><p>In line with the Consumer Protection (E-Commerce) Rules, 2020, the Information Technology Act, 2000 and the rules under it, and the Digital Personal Data Protection Act, 2023, complaints and grievances about the Service, payments or your personal data can be sent to our Grievance Officer:</p>
<ul><li><b>Name:</b> {PH}</li><li><b>Designation:</b> Grievance Officer</li><li><b>Email:</b> {PH}</li><li><b>Phone:</b> {PH}</li><li><b>Address:</b> {PH}</li></ul>
<p>We will <b>acknowledge your complaint within 48 hours</b> and aim to <b>resolve it within one month</b> of receiving it. Please include the UPI UTR or Razorpay payment id if your complaint is about a payment, and do not send birth details. If you are not satisfied with our response, you may approach the consumer commission or other authority available to you under Indian law.</p>"""
STATUTORY = "<p>Nothing in these policies excludes or limits any right you have under Indian law (including the Consumer Protection Act, 2019) that cannot lawfully be excluded or limited.</p>"
TERMS = f"""<p>These Terms of Use (“Terms”) govern your use of the KundaliV3 website and reports (the “Service”). The Service is offered under the name {SERVICE} and is operated by {BIZ} (“we”, “us”).</p>
<h2>1. Acceptance</h2><p>By using the Service, or by paying for or unlocking a report, you agree to these Terms, our <a href="/privacy">Privacy policy</a> and our <a href="/refund">Refund policy</a>. Before you pay, you are asked to tick a box confirming this. If you do not agree, please do not use the Service.</p>
<h2>2. The Service</h2><p>The Service produces a computer-generated Vedic astrology (janma patrika) report from the birth details you enter: name, date, time and place of birth. A short preview is free. For ₹251 per report you can unlock the full report, PDF download and audio for one set of birth details, in English, Hindi and Bilingual. The report is produced automatically by software; it is not a personal consultation.</p>
<h2>3. Eligibility</h2><p>You must be at least 18 years old, or use the Service with the consent and supervision of a parent or legal guardian. If you enter another person’s birth details (including a child’s), you confirm you have their permission, or their parent’s or guardian’s permission, to do so.</p>
<h2>4. Your responsibilities</h2><p>You are responsible for entering accurate and complete birth details. The results depend entirely on the date, time and place you enter; a wrong or approximate birth time or place can change them. We do not check the details you enter.</p>
<h2>5. Price and payment</h2><ul><li>The price is {PRICE_LINE} The price is shown in the unlock dialog before you pay, and the amount you pay is always calculated by our server.</li>
<li>We do not use countdowns, “limited time” claims or other urgency tactics. If the price changes, the new price is shown before you pay and applies only to later purchases.</li>
<li><b>Coupons:</b> a coupon gives the discount shown when you apply it, only while it is active, within any usage limit and before its expiry. When you apply a coupon, the dialog shows its expiry date (valid until 11:59 pm IST on that date) or states that it has no set expiry date. One coupon per report. A coupon that brings the price to ₹0 unlocks the report without payment. Coupons have no cash value and cannot be exchanged.</li>
<li><b>UPI (manual verification):</b> you pay the amount shown to our UPI ID and then submit the 12-digit UPI reference number (UTR) and a screenshot of the payment. Each UPI payment is checked by hand against our account before the report unlocks, so approval is not instant and may take some time. If a payment cannot be matched, the request is declined and the report stays locked; see the <a href="/refund">Refund policy</a> for what to do if money left your account.</li>
<li>Card and other online payments, when offered, are processed by Razorpay under its own terms and privacy policy.</li></ul>
<h2>6. Digital delivery and access</h2><p>The full report is delivered digitally on screen, with PDF and audio, as soon as payment is approved. An unlock is valid only for the birth details it was bought for, and only on the device and browser used to pay (it is stored in that browser, as there are no accounts). An unlock lasts 24 hours; an approved UPI payment can be reopened on the same device and browser for 30 days. Please download the PDF while your unlock is active. Clearing browser data or using another device or browser will not carry the unlock across.</p>
<h2>7. Intellectual property</h2><p>© Shubham Kedia. All rights reserved in the report text and design and in the “Shubham Kedia” and KundaliV3 branding. You may download and keep your report for personal, non-commercial use. The software that runs the Service is open source and is licensed under the GNU Affero General Public License v3.0; its complete source code and licence text are available from the <a href="/licence">Open-source licence</a> page. Nothing in these Terms limits the rights that licence gives you in the software.</p>
<h2>8. Privacy</h2><p>Your birth details are used only to compute the report in memory and are not stored. See the <a href="/privacy">Privacy policy</a> for exactly what is collected, why, how long it is kept and how to ask for deletion.</p>
<h2>9. Disclaimer</h2><p><b>The report is for guidance and for spiritual or entertainment purposes only.</b> Astrology is a traditional belief system, not a science, and its results cannot be verified. The report is <b>not</b> medical, legal, financial, marital, psychological or any other professional advice, and must not be used in place of such advice. We do not guarantee any outcome, event or result. Any remedies (such as mantras, gemstones, fasting, charity or rituals) are suggestions only; follow them at your own discretion and risk, and consult a qualified professional for health, legal, financial or personal decisions. Do not make important decisions on the report alone. <b>This is a computer-generated report. For important life decisions, please consult a qualified astrologer.</b> <b>Purchase at your own risk.</b> To the extent permitted by law, the Service is provided “as is” and “as available”.</p>
<h2>10. Limitation of liability</h2><p>To the extent permitted by law, we are not liable for any indirect, incidental, special or consequential loss, or for any decision you make or action you take based on the report, and our total liability for any claim relating to the Service is limited to the amount you actually paid for the report concerned.</p>{STATUTORY}
<h2>11. Prohibited use</h2><p>You must not: use the Service for any unlawful purpose; enter another person’s details without their permission; resell, republish or commercially distribute reports; attempt to bypass payment, unlocks, coupons or rate limits; submit false payment details, UTRs or screenshots; probe, overload or attack the Service; or upload anything other than a genuine payment screenshot. We may refuse or end access for misuse, and false payment claims may be reported to the authorities.</p>
<h2>12. Changes to these Terms</h2><p>We may update these Terms from time to time. The “Last updated” date above shows the latest version, which applies from the time it is posted. Purchases already made remain under the Terms in force when you paid.</p>
<h2>13. Governing law and jurisdiction</h2><p>These Terms are governed by the laws of India. Subject to your rights under consumer protection law to file a complaint where you live or where you made the purchase, the courts at {PH} (city) have jurisdiction.</p>
{GRIEVANCE.replace('<h2 id="grievance">Grievance Officer</h2>', '<h2 id="grievance">14. Grievance Officer</h2>')}
<h2>15. Contact</h2><p>{BIZ}<br>Address: {PH}<br>Email: {PH}<br>Phone: {PH}<br>See also the <a href="/contact">Contact</a> page. Please do not send birth details by email.</p>"""
REFUND = f"""<p>This policy applies to all purchases on {SERVICE}, operated by {BIZ}. It is shown, with a link, in the unlock dialog before you pay, and you confirm it by ticking the consent box.</p>
<h2>No refunds: all sales are final</h2><p><b>Purchase at your own risk.</b> The report is for guidance and for spiritual or entertainment purposes only. The full report is a digital product that is delivered as soon as it is unlocked, so <b>once the full report has been unlocked or delivered, refund requests will not be accepted</b>, including requests based on:</p>
<ul><li>dissatisfaction with the predictions, interpretations or remedies;</li><li>wrong, incomplete or approximate birth details entered by you;</li><li>change of mind, or buying by mistake;</li><li>losing access after clearing browser data or changing device or browser.</li></ul>
<p>Orders cannot be cancelled after the report has been unlocked.</p>
<h2>Payment problems (not a refund for the service)</h2><p>This only covers money that reached us without a report being delivered for it:</p>
<ul><li><b>Duplicate payment:</b> you paid more than once for the same report; or</li><li><b>Report never unlocked:</b> your payment reached our account but the full report was never unlocked for it, for example because your UPI request was declined.</li></ul>
<p>Please tell us within <b>7 days</b> of payment, quoting the 12-digit UPI UTR (or the Razorpay payment id starting with <b>pay_</b>). After checking it against our account, we will resolve it either by unlocking the report you paid for, or by returning the extra or unmatched amount to the original payment method. Please do not send birth details.</p>
<h2>UPI payments</h2><p>UPI payments are verified by hand, so a pending request is not a refusal. If your UPI request was declined but the money left your account and reached ours, contact us as above with the UTR.</p>
<h2>Complaints</h2><p>Any complaint, including about this policy, can be sent to our <a href="/terms#grievance">Grievance Officer</a>. Every complaint is acknowledged within 48 hours and we aim to resolve it within one month.</p>{STATUTORY}
<h2>Contact</h2><p>Email: {PH}<br>Phone: {PH}<br>See also the <a href="/contact">Contact</a> page.</p>"""
PRIVACY = f"""<p>This policy explains what personal data {SERVICE}, operated by {BIZ}, collects, why, how long it is kept and your choices. It is written to match how the Service actually works.</p>
<h2>1. Birth details: used once, never stored</h2><p>To make a report you enter a name, gender, date, time and place of birth (and, if you choose guna milan, the same for a partner). These details are sent to our server only to compute the report in memory. They are discarded as soon as the report is sent back: they are not saved in any database or file, not written to logs, and not used for anything else. We have no accounts, no advertising or analytics cookies, and no tracking.</p>
<h2>2. Data kept only if you pay by UPI</h2><p>To check a UPI payment by hand we keep: your name as entered, a keyed one-way fingerprint of the birth details (so the unlock matches the right report; the details themselves cannot be read back from it), the UTR, the amount, any coupon code, the payment screenshot and, if you give it, a phone number or email. <b>Why:</b> to verify your payment, unlock the report, handle payment problems and prevent fraud. <b>How long:</b> screenshots are deleted 7 days after we approve or decline the request; requests are deleted 14 days after submission if still pending, and 90 days after a decision. This data is stored in a private storage area with our hosting provider (Vercel) and can be seen only by us.</p>
<p><b>Abuse protection:</b> when a UPI request is submitted (or an admin sign-in fails), we keep a keyed one-way code derived from the IP address, only to enforce rate limits. It cannot be turned back into the IP address and is deleted after 1 day.</p>
<h2>3. Data kept in your own browser</h2><p>Your browser stores the unlock token for a paid report (valid 24 hours) and the ids of your UPI requests (up to 31 days), so the report can unlock on that device. These contain no birth details. You can delete them at any time by clearing this site’s data in your browser.</p>
<h2>4. Services that receive some data</h2><ul><li><b>Vercel</b> (hosting): processes requests to run the site; like any web server it sees your IP address and browser details.</li>
<li><b>Open-Meteo</b> (place search): the place name you type is sent from your browser to look up coordinates.</li>
<li><b>Google Fonts</b>: the report page loads fonts from Google, which sees your IP address.</li>
<li><b>Microsoft speech service</b>: if you press “Listen”, a short text summary of the report is sent to create the audio.</li>
<li><b>Razorpay</b> (only if card or other online payment is offered and you use it): processes the payment under its own privacy policy. Birth details are not sent to Razorpay.</li></ul>
<p>We do <b>not sell</b>, rent or share your personal data for advertising or marketing.</p>
<h2>5. Consent</h2><p>By submitting your birth details you consent to their use for computing the report as described above. Before you pay, you confirm by ticking a box that you agree to the Terms, this Privacy policy and the No-Refund policy. You may withdraw consent and ask us to delete your UPI payment data at any time (see below); withdrawal does not affect processing already done.</p>
<h2>6. Children</h2><p>The Service is for people aged 18 or over. A person under 18 may use it only with the consent and supervision of a parent or legal guardian, who should enter the details and make any payment.</p>
<h2>7. Your rights and deletion on request</h2><p>You may ask us for a summary of the payment data we hold about you, to correct it, or to delete it, by writing to the contact below with your UTR or payment id. We will act on deletion requests unless we must keep the data for a legal reason, such as a payment dispute. As we do not store birth details, there are none to return or delete.</p>
<h2>8. Security</h2><p>We use HTTPS, security headers, rate limits, a private storage area and access control for the admin area. No system is perfectly secure, but we keep only the minimum data listed above.</p>
{GRIEVANCE}
<h2>Contact</h2><p>{BIZ}<br>Email: {PH}<br>Phone: {PH}<br>Address: {PH}</p>"""
CONTACT = f"""<p>For payments, payment problems or questions about KundaliV3:</p><ul>
<li><b>Business / legal name:</b> {PH}</li><li><b>Registered address:</b> {PH}</li><li><b>Email:</b> {PH}</li><li><b>Phone:</b> {PH}</li><li><b>Support hours:</b> {PH}</li></ul>
<p>When writing about a payment, include only the Razorpay payment id or the UPI UTR. Please do not send birth details.</p>
{GRIEVANCE}"""
def _lic_text():
    for base in (_Path(__file__).resolve().parent, _Path(__file__).resolve().parent.parent):
        f = base / "LICENSE"
        if f.exists(): return f.read_text()
    return "GNU Affero General Public License v3.0: https://www.gnu.org/licenses/agpl-3.0.txt"
def licence_body():
    return (f"""<p>KundaliV3 is free software: you can redistribute it and/or modify it under the terms of the GNU Affero General Public License, version 3, as published by the Free Software Foundation. It is distributed in the hope that it will be useful, but without any warranty; without even the implied warranty of merchantability or fitness for a particular purpose. See the licence text below.</p>
<p><b>Complete corresponding source code:</b> <a href="/api/source" rel="nofollow">download kundaliv3-source.zip</a> (includes the build script and all third-party licence files).</p>
<h2>Copyright notices</h2><ul><li>KundaliV3 software: Copyright © 2026 {BIZ}. Licensed under AGPL-3.0.</li>
<li>PyJHora: Copyright © 2022 Sundar Sundaresan and Open Astro Technologies, USA. Licensed under AGPL-3.0.</li>
<li>pyswisseph and the Swiss Ephemeris: Copyright © Stanislas Marquis and Astrodienst AG, Switzerland. Licensed under AGPL-3.0.</li>
<li>Other Python packages are listed in <code>requirements.txt</code> in the source archive and remain under their own licences.</li></ul>
<p>The report text and design and the “Shubham Kedia” name are not licensed under the AGPL: © Shubham Kedia. All rights reserved.</p>
<h2>GNU Affero General Public License v3.0</h2><pre style="white-space:pre-wrap;font-size:12px;line-height:1.45;max-height:60vh;overflow:auto;background:rgba(0,0,0,.04);padding:12px;border-radius:12px">{_html.escape(_lic_text())}</pre>""")
PAGES = {"terms": ("Terms of use", TERMS), "privacy": ("Privacy policy", PRIVACY), "refund": ("Refund policy", REFUND), "contact": ("Contact us", CONTACT)}
