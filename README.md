# kundali.lifebook

Vedic birth-chart (kundali) web app: calculates a chart, shows free tools (Panchang, matching and more), and sells
two reports, Basic Kundali / Janma Patrika (V6, ₹599) and Life Diary (V8, ₹499). The retired Life Book (V7) remains accessible only to existing purchases. Payments are manual UPI by default, with Razorpay ready
to switch on (see [PAYMENTS.md](PAYMENTS.md)).

The live site is deployed from the **`lifebook-live`** branch. `master` holds an older version of the app.

## Stack
- Python 3.12 (see `.python-version`), FastAPI in `app.py`, with routes in `routes/`.
- Chart engine in `kundali/`, with the vendored PyJHora library and Swiss Ephemeris data in `vendor/jhora/`.
- Static pages in `web/`.
- Storage for payment requests, coupons and admin sessions: Vercel Blob (private). Locally, a folder is used instead.
- Hosting: Vercel (`vercel.json`, built with `build_deploy.sh`).

## Local setup
```sh
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
export UNLOCK_TOKEN_SECRET=$(python -c "import secrets; print(secrets.token_hex(32))")
export ADMIN_PASSWORD=$(python -c "import secrets; print(secrets.token_hex(8))")
export ALLOW_DEMO=1          # local only: lets you unlock reports without paying
uvicorn app:app --reload --port 8000
```
Open http://127.0.0.1:8000 and the admin pages at http://127.0.0.1:8000/admin.
Without `BLOB_READ_WRITE_TOKEN`, local data is kept in `/tmp/kv3store` (change it with `KV3_LOCAL_STORE`).

## Environment variables
| Variable | Required | Purpose |
| --- | --- | --- |
| `UNLOCK_TOKEN_SECRET` | yes | Signs unlock tokens (32+ random characters). `UNLOCK_TOKEN_SECRET_OLD` keeps old tokens valid during a rotation. |
| `ADMIN_PASSWORD` | yes | Password for `/admin` (at least 8 characters). |
| `PAYMENT_MODE` | yes | `upi`, `razorpay` or `both`. Never `demo` in production. |
| `UPI_ID`, `UPI_PAYEE_NAME` | for UPI | UPI address and payee name shown to customers. |
| `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`, `RAZORPAY_WEBHOOK_SECRET` | for Razorpay | Razorpay API keys and webhook secret. |
| `BLOB_READ_WRITE_TOKEN` | yes (production) | Private Vercel Blob store for payment requests and coupons. |
| `CRON_SECRET` | yes (production) | Protects `/api/cron/cleanup`. Without it the clean-up job rejects every call and old records are never deleted. |
| `ADMIN_ALLOWED_IPS` | no | Comma-separated IPs allowed to open `/admin`. |
| `OWNER_NAME`, `CONTACT_EMAIL`, `CONTACT_PHONE`, `OWNER_ADDRESS`, `SUPPORT_HOURS`, `GSTIN` | no | Shown on the Contact page when set. |
| `SITE_URL` | no | Canonical site URL. |
| `KV3_AI_URL`, `KV3_AI_KEY`, `KV3_AI_MODEL` | no | Optional AI answers in the free tools. |
| `ALLOW_DEMO` | no | Enables the free demo unlock. Never set it in production. |

Never commit a `.env` file. `.gitignore` excludes `.env*` (except `.env.example`).

## Tests
```sh
pip install -r requirements.txt -r requirements-dev.txt
python tests/run_all.py
# include the phone-screen browser test:
python -m playwright install chromium && KV3_BROWSER_TESTS=1 python tests/run_all.py
```
GitHub Actions runs the full suite on every push and pull request.

## Deployment
Vercel builds from GitHub with `lifebook-live` as the production branch. See [DEPLOY_CHECKLIST.md](DEPLOY_CHECKLIST.md)
for the one-time setup, environment variables, firewall rate limits and post-deploy checks.

To build the deploy bundle locally:
```sh
sh build_deploy.sh /tmp/kv3deploy
```
The script refuses to clear an empty path, `/`, or anything inside (or containing) the source tree.

## License
See [LICENSE](LICENSE) and [LICENSE-NOTES.md](LICENSE-NOTES.md).
