# Plugg API examples

Buy virtual phone numbers for SMS verification (WhatsApp, Telegram, TikTok, Google and 150+ services) from your own code, app or Telegram bot, using the [Plugg API](https://pluggafrica.com/api).

[Plugg](https://pluggafrica.com) is a virtual number marketplace built in Enugu, Nigeria. You pay from a Plugg wallet (card in US dollars, USDT, mobile money or naira), set your own resale price, and if a code never arrives the money goes back to your wallet automatically.

This repository has small, copy-paste examples in **cURL, JavaScript (Node), Python and PHP**, plus a **Telegram reseller bot** you can run in a few minutes.

## Quick start

1. Create a free account at [pluggafrica.com](https://pluggafrica.com) and top up your wallet.
2. Create an API key on the [API page](https://pluggafrica.com/api). Keep it secret, like a password.
3. Copy `.env.example` to `.env` and put your key in it.
4. Run any example below.

```bash
export PLUGG_KEY=plg_live_your_key_here
curl -X POST https://pluggafrica.com/api/v1/orders \
  -H "Authorization: Bearer $PLUGG_KEY" \
  -H "Content-Type: application/json" \
  -d '{"service":"whatsapp","country":"usa"}'
```

## Examples

| Folder | What it does |
| --- | --- |
| [`examples/curl`](examples/curl/buy-number.sh) | Buy a number, wait for the code, cancel if none comes |
| [`examples/node`](examples/node/buy-number.mjs) | Same flow in JavaScript (Node 18+, no packages) |
| [`examples/python`](examples/python/buy_number.py) | Same flow in Python (`requests`) |
| [`examples/php`](examples/php/buy_number.php) | Same flow in PHP (cURL) |
| [`examples/telegram-bot`](examples/telegram-bot/bot.py) | A Telegram bot that sells numbers to your own customers at your own price |

## Endpoints

Base address: `https://pluggafrica.com/api/v1`
Send `Authorization: Bearer <your key>` on every request.

| Request | What it does |
| --- | --- |
| `GET /balance` | Your wallet balance in naira |
| `GET /countries` | Every country with its slug (for example `usa`, `england`) |
| `GET /services?country=usa` | Services in a country, with the starting price and stock |
| `GET /operators?country=usa&service=whatsapp` | Each mobile line with price, stock and success rate. One is marked recommended |
| `POST /orders` | Buy a number. Body: `{"service":"whatsapp","country":"usa","operator":"any"}` (`operator` is optional) |
| `GET /orders/{id}` | Order status, and the code once it arrives. Check every 5 to 10 seconds |
| `POST /orders/{id}/cancel` | Cancel an order with no code yet. The money goes back to your wallet |
| `GET /orders` | Your last 50 orders |

An order is `waiting`, `received`, `refunded` or `cancelled`. A number stays open for about 15 minutes; if no code arrives, the money goes back to your wallet by itself.

### Errors

Every error looks like `{"ok":false,"error":{"code":"...","message":"..."}}`. The message is safe to show to your own customers.

| HTTP | code | Meaning |
| --- | --- | --- |
| 401 | `invalid_key` | Missing, wrong or revoked key |
| 402 | `insufficient_balance` | Not enough in your wallet (`needed_ngn` tells you the price) |
| 409 | `out_of_stock` | No number right now. Nothing was charged |
| 409 | `code_received` | You tried to cancel an order that already has a code |
| 429 | `rate_limited` | 60 requests and 10 purchases per minute per account |
| 503 | `restocking` | Restocking for a few minutes. Nothing was charged |

Full documentation: [pluggafrica.com/api](https://pluggafrica.com/api)

## Tips that save money

- Call `/operators` first and pick a line with a good success rate. For WhatsApp, real-SIM lines deliver more often than the cheapest lines. Plugg publishes its own [delivery data](https://pluggafrica.com/guides/otp-delivery-rates-real-data-2026/).
- Ask for the code once and wait. Most codes arrive in 1 to 3 minutes.
- Never put your key in a web page or mobile app. Keep it on your server or in your bot's settings.

## Want the whole website, not just the API?

The [Virtual number business kit](https://pluggafrica.com/sms-activation-website-script/) is the full source code that runs pluggafrica.com: storefront, numbers engine, wallet with automatic refunds, and card, crypto and naira payments.

## Rules

Numbers are for receiving one verification code. Follow the terms of the apps you verify and do not use numbers for fraud or spam. Accounts that abuse the API are switched off.

## Help

Message Plugg Support on Telegram: [t.me/pluggdng](https://t.me/pluggdng)

## License

MIT. See [LICENSE](LICENSE).
