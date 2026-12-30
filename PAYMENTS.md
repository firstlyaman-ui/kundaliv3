# Payments

New sale catalogue: Basic Kundali / Janma Patrika ₹599 and Life Diary ₹499. Life Book is retired; historical UPI approvals, signed Razorpay orders and valid paid unlocks remain compatible.

Today (live): manual UPI. The customer pays to the UPI ID, enters the 12-digit UTR, and you approve it at /admin.

Ready and tested, switched off: Razorpay (card, UPI, netbanking, wallets) as the main way to pay, with manual UPI
kept as a backup tab. The whole flow is covered by `tests/test_razorpay_flow.py` using stand-in keys: the price
always comes from the server, a forged or reused payment cannot unlock anything, and an unlock opens only the
product that was paid for.

## Switch Razorpay on
1. Razorpay dashboard: finish account activation (KYC). Settings > API Keys > Generate Live Key.
2. Razorpay dashboard: Settings > Webhooks > Add: URL `https://kundaliv3.vercel.app/api/pay/webhook`, event
   `payment.captured`, and a webhook secret you make up.
3. Vercel > Project kundaliv3 > Settings > Environment Variables (Production):
   - `RAZORPAY_KEY_ID` = the live key id (starts `rzp_live_`)
   - `RAZORPAY_KEY_SECRET` = the live key secret
   - `RAZORPAY_WEBHOOK_SECRET` = the webhook secret from step 2
   - `PAYMENT_MODE` = `both` (Razorpay first, UPI as backup) or `razorpay` (Razorpay only)
4. Redeploy (Vercel > Deployments > latest > Redeploy). Nothing else changes in the code.
5. Make one real purchase of each product, check the right report opens, and refund yourself from Razorpay.

To switch back at any time, set `PAYMENT_MODE` to `upi` and redeploy.

## Known gap
If a customer pays by Razorpay and closes the tab before the page confirms, the payment is captured but their browser
has no unlock. The webhook already records the payment id in the server log; until a restore page exists, find the
payment in Razorpay and unlock it for them with a coupon, or refund.
