# EVONIX AUTOORDER

Telegram order bot using Python 3.12, Aiogram 3, and MySQL.

## Initial features

- Telegram inline-button interface and /start.
- Admin-managed manual NOKOS stock by country.
- Country selection followed by buttons for available stock IDs only.
- Stock is reserved when selected, preventing two users from selecting it simultaneously.
- MySQL persistence and environment-based secrets.
- Midtrans Snap client foundation.
- Medanpedia SMM menu placeholder pending confirmation of the account's current API details.

## Setup

1. Install Python 3.12 and MySQL.
2. Create a database named evonix_autoorder.
3. Copy .env.example to .env and enter real credentials.
4. Install dependencies: pip install -r requirements.txt
5. Run: python -m app.main

## Admin commands

- /addcountry Nama_Negara KODE — e.g. /addcountry Indonesia ID
- /addstock KODE_NEGARA NOMOR HARGA — e.g. /addstock ID +628123456789 15000
- /stock — show available stock count

Set numeric Telegram user IDs in ADMIN_IDS, separated by commas.

## Integrations and production readiness

Midtrans Snap request support is provided in app/payments.py. Payment completion must be based on a verified Midtrans notification/signature, never on a browser redirect alone.

The SMM menu is intentionally a placeholder until the provider endpoint, request fields, service catalogue, and status behavior are verified against current Medanpedia documentation.

This is an initial scaffold, not a production-ready deployment. Before launch, add payment webhook verification, order reconciliation, reserved-stock expiry/release, admin audit logs, rate limiting, and the full SMM order flow. Do not commit .env or real API credentials.
