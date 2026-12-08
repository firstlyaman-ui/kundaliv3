# Deploy checklist (Vercel)

I cannot deploy for you. Unzip, then run `vercel --prod` from this folder (or push to GitHub with Vercel connected).

## Environment variables (Project Settings > Environment Variables, Production)
Required
- UNLOCK_TOKEN_SECRET: long random string (32+ characters). Signs every unlock token.
- ADMIN_PASSWORD: strong password for /admin.
- PAYMENT_MODE: "upi" or "razorpay". Never "demo" in production.
- UPI_ID and UPI_PAYEE_NAME for UPI; or RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET, RAZORPAY_WEBHOOK_SECRET for Razorpay.
- BLOB_READ_WRITE_TOKEN: Vercel Blob (stores payment requests).
Shown on the Contact page (set what applies; unset values are simply not shown)
- OWNER_NAME, CONTACT_EMAIL, CONTACT_PHONE, OWNER_ADDRESS, SUPPORT_HOURS, GSTIN
Optional
- CRON_SECRET (cleanup job). Do NOT set ALLOW_DEMO in production.

## Vercel Firewall rate limits (the in-app limiter is per instance)
Add rules for /admin/login, /api/upi/*, /api/pay/*, /api/coupon/*, /api/v6/ticket. Start with 10 per minute per IP on /admin/login and 30 per minute on the others.

## After deploying
1. Open /terms, /privacy, /refund, /contact and check the owner details.
2. Make one real test purchase (and one with a coupon). Confirm the unlock opens the right report. Refund yourself.
3. Open the site on a real phone (light and dark mode) and print one report to PDF.
4. Run: python tests/test_security.py and python tests/test_catalogue.py against your local copy before each change.
