"""Short Terms, Privacy, Refund and Contact pages, plus the open-source licence notice.

This service is for entertainment. The pages are deliberately short and say so plainly.
Owner details come from environment variables and are shown only when set (nothing is left as a visible placeholder):
  OWNER_NAME, CONTACT_EMAIL, CONTACT_PHONE, OWNER_ADDRESS, SUPPORT_HOURS, GSTIN
"""
import os, html as _html
from pathlib import Path as _Path

def _e(name): return os.environ.get(name, "").strip()
OWNER = _e("OWNER_NAME") or "the owner of kundali.lifebook"
GSTIN = _e("GSTIN")                      # shown only if the owner is GST-registered and sets it
SERVICE = "kundali.lifebook"
UPDATED = "1 December 2026"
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

def page(slug, title, body, noindex=False):
    tabs = "".join(f'<a href="/{s}"{" class=on" if s == slug else ""}>{t}</a>' for s, t in
                   (("", "← kundali.lifebook"), ("terms", "Terms"), ("privacy", "Privacy"), ("refund", "Refunds"), ("contact", "Contact")))
    robots = '<meta name="robots" content="noindex,nofollow">' if noindex else ''
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{robots}'
            f'<title>{title} · {SERVICE}</title><style>{CSS}</style></head><body><main><nav>{tabs}</nav><div class="card"><h1>{title}</h1>'
            f'<p class="u" style="margin-top:0">Last updated: {UPDATED}</p>{body}</div>'
            f'<p class="u" style="text-align:center">© {SERVICE} · <a href="/licence">Open-source licence</a></p></main></body></html>')

TERMS = f"""<p><b>{SERVICE} is for entertainment and general information only.</b></p>
<h2>1. What you get</h2>
<p>Your report is created by a computer from the birth details you enter, using traditional Vedic astrology rules. Astrology is a traditional belief system and is not a science. Nothing in a report is a prediction you can rely on, and we do not promise that it is accurate, complete or right for you.</p>
<h2>2. Not advice</h2>
<p>A report is not medical, legal, financial, psychological or any other professional advice. Do not use it to decide anything important. For those matters, speak to a qualified professional.</p>
<h2>3. No legal obligation</h2>
<p>Nothing on this site or in a report creates a legal obligation, promise, warranty or duty of care on the part of {OWNER}. You use the service entirely at your own risk and you are responsible for what you decide to do. To the extent the law allows, we are not liable for any loss, harm or decision connected with using it. Nothing here removes a right that the law does not allow to be removed.</p>
<h2>4. Your details</h2>
<p>You are responsible for the details you enter; a different birth time or place gives a different report. Enter only your own details, or those of someone who agreed.</p>
<h2>5. Payment</h2>
<p>Basic Kundali / Janma Patrika (₹599) and Life Diary (₹499) are the two reports available for new purchases. The previous Life Book is no longer sold; existing valid unlocks and pending payment confirmations remain supported. The price in Indian rupees is shown before you pay and includes all taxes. A payment unlocks one report for the birth details you entered, on the device you used, as shown at checkout. See <a href="/refund">Refunds</a>.</p>
<h2>6. Content</h2>
<p>The report text and design belong to {SERVICE}. You may keep and print your own report. Please do not copy, resell or scrape the service. The software is open source: see the <a href="/licence">licence</a>.</p>
<h2>7. Changes and law</h2>
<p>We may change the service or these terms at any time; the date above shows the latest version. These terms are governed by the laws of India.</p>"""

REFUND = f"""<p>A report is digital and is delivered as soon as you pay, so a payment is <b>final once your report has opened</b>.</p>
<p>If you were charged but your report did not open, or you were charged twice, write to us (see <a href="/contact">Contact</a>) within 7 days with the payment id or UPI UTR. We will unlock the report or refund the failed or extra payment to the same payment method.</p>
<p>We cannot refund because the report did not match your expectations or your life; it is for entertainment (see <a href="/terms">Terms</a>).</p>"""

PRIVACY = f"""<p>The short version: we do not keep your birth details.</p>
<h2>What we do with your details</h2>
<ul><li><b>Birth details:</b> used in memory to build your report and discarded when it is sent back. We do not store them or the report.</li>
<li><b>Optional marital status:</b> adults may leave it blank or choose a status to make the report wording relevant. It does not alter the birth chart, payment or access token. It is processed only for the report and is not stored by the server; saved profiles and purchased reports retain the chosen setting locally in your own browser. Children receive no adult marital context.</li>
<li><b>Saved profiles:</b> if you choose to save a profile, it stays in your own browser. Clear it from your browser at any time.</li>
<li><b>Unlock:</b> after payment, a signed unlock token and the details of the report you unlocked are kept in your own browser, so the report opens again after a refresh or an update. The browser keeps up to 12 recent reports and 12 unlock tokens. Use “Remove personal data” to erase local records. Keep your payment reference first. Access does not transfer automatically. If you lose it, contact support with your payment ID or UTR for a purchase check.</li></ul>
<h2>Life Book feedback</h2>
<p>When you save ticks on an eligible paid Life Book, we store matching and missed event categories (which can include health), years and optional months against both your verified purchase entitlement and a keyed chart identifier. Free-coupon unlocks do not persist ticks on the server; ticks apply to the current rebuild only. Previously saved chart-only records are no longer reloaded because they cannot be safely attributed to one purchase; they expire in scheduled cleanup. You can re-enter the ticks. Current saved ticks stop being used after 90 days from the latest save and are removed in scheduled cleanup. Clear all ticks and save again to delete your current entitlement record, or <a href="/contact">contact support</a> for help.</p>
<h2>Payments</h2>
<ul><li><b>Razorpay:</b> card, UPI and netbanking are handled by Razorpay. We receive the payment id and status, not your card details.</li>
<li><b>Manual UPI:</b> we keep the name you give, any contact detail you add, the UTR, the amount, the payment screenshot you upload and a code (hash) of the report details, so that we can check the payment and unlock your report. The screenshot is deleted 7 days after we decide, an undecided request after 14 days, and a decided request after 90 days.</li></ul>
<h2>Other services your browser contacts</h2>
<ul><li>Google Fonts (to show the fonts) and Open-Meteo (the place name you type is sent to find coordinates).</li>
<li>Baby names and the gemstone guide use the birth date, time, selected coordinates and time zone for the current calculation. We do not send birth details to AI or the reference publishers for these tools. Opening a reference visits its publisher’s site.</li>
<li>Chart data is an optional private download. It includes the effective birth instant, time adjustment, chart positions and dasha timeline. Anyone with the file can read it. Removing browser data does not delete downloaded files. A connected AI app may send chart facts to its provider.</li>
<li>Opening Ask from a report passes a short chart summary through this tab’s session storage. The tools page clears the handoff when it opens. It does not send the chart to AI automatically.</li>
<li>Ask your kundali is optional. After you allow sharing, Pollinations or our configured external AI provider receives your question, up to six recent chat messages and chart facts including approximate age and planetary periods. If the service runs through our server, the server also receives your birth inputs to calculate those facts. We exclude the original name, place, date and time fields from the AI prompt. Anything you type can reach the provider. Keep private information out of questions. The provider controls its own retention.</li>
<li>Microsoft’s online voice service, only if you press the speaker button in an unlocked report: the passage being read goes through our server to that service and comes back as audio. Nothing else is sent, and we do not keep the text or the audio.</li>
<li>Razorpay, when you choose to pay with it.</li></ul>
<h2>What we do not do</h2>
<p>No advertising, no tracking cookies, and we do not sell or share your data. The service is for adults; if you are under 18, please use it with a parent.</p>
<h2>Your choices</h2>
<p>To have your payment record deleted, write to us (see <a href="/contact">Contact</a>) with the payment id or UTR; we will delete it sooner unless the law needs us to keep it.</p>"""

def _contact_rows():
    rows = []
    for label, val in (("Name", _e("OWNER_NAME")), ("Email", _e("CONTACT_EMAIL")), ("Phone", _e("CONTACT_PHONE")),
                       ("Address", _e("OWNER_ADDRESS")), ("Support hours", _e("SUPPORT_HOURS")), ("GSTIN", GSTIN)):
        if val: rows.append(f"<li><b>{label}:</b> {_html.escape(val)}</li>")
    return rows
def contact_body():
    rows = _contact_rows()
    lines = f"<ul>{''.join(rows)}</ul>" if rows else "<p>Please use the contact details given with your payment confirmation.</p>"
    return ("<p>For payment problems or questions:</p>" + lines +
            "<p>When writing about a payment, include only the Razorpay payment id or the UPI UTR. Please do not send birth details.</p>")
CONTACT = contact_body()

def _lic_text():
    for base in (_Path(__file__).resolve().parent, _Path(__file__).resolve().parent.parent):
        f = base / "LICENSE"
        if f.exists(): return f.read_text()
    return "GNU Affero General Public License v3.0: https://www.gnu.org/licenses/agpl-3.0.txt"
def licence_body():
    return (f"""<p>{SERVICE} is free software: you can redistribute it and/or modify it under the terms of the GNU Affero General Public License, version 3, as published by the Free Software Foundation. It is distributed in the hope that it will be useful, but without any warranty. See the licence text below.</p>
<p><b>Complete corresponding source code:</b> <a href="/api/source" rel="nofollow">download kundali-lifebook-source.zip</a> (includes the build script and all third-party licence files).</p>
<h2>Copyright notices</h2><ul><li>{SERVICE} software: Copyright © 2026 {_html.escape(OWNER)}. Licensed under AGPL-3.0.</li>
<li>PyJHora: Copyright © 2022 Sundar Sundaresan and Open Astro Technologies, USA. Licensed under AGPL-3.0.</li>
<li>pyswisseph and the Swiss Ephemeris: Copyright © Stanislas Marquis and Astrodienst AG, Switzerland. Licensed under AGPL-3.0.</li>
<li>Other Python packages are listed in <code>requirements.txt</code> in the source archive and remain under their own licences.</li></ul>
<p>The report text and design and the {SERVICE} name are not licensed under the AGPL: © {SERVICE}. All rights reserved.</p>
<h2>GNU Affero General Public License v3.0</h2><pre style="white-space:pre-wrap;font-size:12px;line-height:1.45;max-height:60vh;overflow:auto;background:rgba(0,0,0,.04);padding:12px;border-radius:12px">{_html.escape(_lic_text())}</pre>""")
PAGES = {"terms": ("Terms of use", TERMS), "privacy": ("Privacy", PRIVACY), "refund": ("Refunds", REFUND), "contact": ("Contact", CONTACT)}
