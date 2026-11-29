# Deploy checklist (Vercel)

I cannot deploy for you. Unzip, then run `vercel --prod` from this folder, or push to GitHub with Vercel connected.

## Environment variables (Project Settings > Environment Variables, Production)
- `UNLOCK_TOKEN_SECRET`: long random string (32+ chars). Required. Signs every unlock token.
- `ADMIN_PASSWORD`: strong password for /admin.
- `PAYMENT_MODE`: `upi` or `razorpay`. Never `demo` in production.
- `UPI_ID`, `UPI_PAYEE_NAME`: for UPI. `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`, `RAZORPAY_WEBHOOK_SECRET`: for Razorpay.
- `BLOB_READ_WRITE_TOKEN`: Vercel Blob (stores payment requests and tick data).
- `CRON_SECRET`: if you use the cron route. `GSTIN`: if shown on invoices.
- Do NOT set `ALLOW_DEMO` in production. With `VERCEL_ENV=production` the free demo unlock is refused unless it is `1`.

## Rate limits (the in-app limiter is per instance and does not hold across serverless instances)
In Vercel > Firewall > Rules, add rate limits for: `/admin/login`, `/api/upi/*`, `/api/pay/*`, `/api/coupon/*`, `/api/v6/ticket`.
Suggested start: 10 requests per minute per IP on `/admin/login`, 30 per minute on the others.

## Before and after a deploy
1. `python tests/test_hard_times.py`, `test_v7_audit.py`, `test_old_births_and_inputs.py`, `test_catalogue.py`, `test_wording_fixes.py`.
2. After deploy, open /terms and check the prices match checkout (V6 599, V7 699).
3. Make one real UPI test purchase with a coupon, confirm the unlock opens the right product, then refund yourself.
4. Have a lawyer read /terms and /refund (they were rewritten to the two-product catalogue).
