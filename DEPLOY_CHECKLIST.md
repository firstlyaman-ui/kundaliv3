# Deploy checklist (Vercel)

The site is built from the GitHub repository (branch `lifebook-live`).

## Automatic deploys (one-time setup)
In Vercel: Project kundaliv3 > Settings > Git > Connect Git Repository > choose `kundaliv3`, then set the
Production Branch to `lifebook-live`. After that, every change saved to `lifebook-live` goes live by itself, and every
other branch gets its own preview link. GitHub runs all the tests on every change (Actions tab, "Tests"); if a
check is red, do not merge that change into `lifebook-live`. To undo a bad deploy: Vercel > Deployments > the previous
good deployment > Promote to Production.

## Site monitor
GitHub checks the live site every 6 hours (Actions tab, "Site check"): the health check, the legal pages, the
Panchang and a chart calculation. If anything fails, GitHub emails the repository owner.

## Environment variables (Project Settings > Environment Variables, Production)
Required
- UNLOCK_TOKEN_SECRET: long random string (32+ characters). Signs every unlock token.
- ADMIN_PASSWORD: strong password for /admin.
- PAYMENT_MODE: "upi", "razorpay" or "both". Never "demo" in production. See PAYMENTS.md to switch Razorpay on.
- UPI_ID and UPI_PAYEE_NAME for UPI; or RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET, RAZORPAY_WEBHOOK_SECRET for Razorpay.
- BLOB_READ_WRITE_TOKEN: Vercel Blob (stores payment requests).
- CRON_SECRET: long random string. The nightly clean-up job (/api/cron/cleanup) rejects every request without it, so old payment records are never deleted if it is missing. Vercel sends it as `Authorization: Bearer <CRON_SECRET>` when it calls the cron.
Shown on the Contact page (set what applies; unset values are simply not shown)
- OWNER_NAME, CONTACT_EMAIL, CONTACT_PHONE, OWNER_ADDRESS, SUPPORT_HOURS, GSTIN
Optional
- Do NOT set ALLOW_DEMO in production.

## Vercel Firewall rate limits (the in-app limiter is per instance)
Add rules for /admin/login, /api/upi/*, /api/pay/*, /api/coupon/*, /api/name_hi. Start with 10 per minute per IP on /admin/login and 30 per minute on the others.

## After deploying
1. Open /terms, /privacy, /refund, /contact and check the owner details.
2. Make one real test purchase (and one with a coupon). Confirm the unlock opens the right report. Refund yourself.
3. Open the site on a real phone (light and dark mode) and print one report to PDF.
4. All tests: `pip install -r requirements.txt -r requirements-dev.txt`, then `python tests/run_all.py`
   (add KV3_BROWSER_TESTS=1 to include the phone-screen test; it needs `python -m playwright install chromium`).
