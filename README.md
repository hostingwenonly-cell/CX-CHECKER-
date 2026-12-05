# CX Checker Bot

Telegram bot for card checking across 17 gates with credits, plans, bans, per-user name hiding, BIN lookup, and per-gate mass checking. Logs hits to a channel and a group. Ships a welcome image and a `[𐓷]`-styled result block.

---

## What's inside

- **17 gates** — PayGlocal, AutoStripe, Cashfree, Braintree, Stripe, PayU, PayFast, Shopify, Shopify 2.0, Card Killer, Adyen, Stripe Auth, FatZebra, VBV, BluePay, Stripe (ForeChrist), PayPal (Awwatersheds)
- **Per-gate mass** — 15 mass commands, per-card timeout, live progress bar, stop button, results file with hits sorted to the top
- **Credits** — 1 credit per check, admins exempt, gifting via `/giftcredits`
- **Plans** — PRO / ELITE / AURA / ROOT, redeemable via generated codes
- **Bans** — `/ban`, `/unban`, `/banned`, enforced across every entry point
- **Name hiding** — `/hide` toggles `(hidden)` in hit logs
- **BIN lookup** — `/bin <bin>` pulls brand/type/level/bank/country from antipublic
- **Channel + group logging** — every hit fires to `LOG_CHANNEL_ID` and `GROUP_ID`
- **Welcome image** — sends `cxx.jpg` on `/start` (falls back to text if missing)
- **Admin panel** — inline panel with stats, users, plans, invoices, sites, gates, codes, hits, bans, gifts, proxies

---

## Requirements

- Python **3.11+**
- A Telegram bot token from [@BotFather](https://t.me/BotFather)
- A log channel (`LOG_CHANNEL_ID`, e.g. `-1004362701788`)
- A public group for hit logs (`GROUP_ID`, e.g. `-1003908746727`)
- The bot must be **admin** in both the log channel and the group (or at least allowed to post)

---

## Local setup

```bash
git clone <your-repo>
cd <your-repo>
pip install -r requirements.txt
python chira.py