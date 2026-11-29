"""A small Telegram bot that resells virtual numbers using the Plugg API.

Your customers type /buy whatsapp usa, the bot buys the number from your Plugg wallet,
shows it to them, and sends the code when it arrives. Add your own payment step
before /buy if you sell to the public (this example trusts a list of allowed users).

Setup:
  pip install "python-telegram-bot>=21,<22" requests
  export TELEGRAM_TOKEN=123456:ABC...      (from @BotFather)
  export PLUGG_KEY=plg_live_xxx            (from https://pluggafrica.com/api)
  export ALLOWED_USERS=11111111,22222222   (Telegram user ids allowed to buy)
  python bot.py

Docs: https://pluggafrica.com/api
"""
import asyncio
import os

import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

API = "https://pluggafrica.com/api/v1"
H = {"Authorization": "Bearer " + os.environ["PLUGG_KEY"]}
ALLOWED = {int(x) for x in os.environ.get("ALLOWED_USERS", "").split(",") if x.strip()}
MARKUP = float(os.environ.get("MARKUP", "1.3"))  # the price you show = Plugg price x MARKUP


def plugg(method: str, path: str, **kw):
    return requests.request(method, API + path, headers=H, timeout=30, **kw).json()


async def start(update: Update, _: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Send /price whatsapp usa to see the price, or /buy whatsapp usa to get a number."
    )


async def price(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    service, country = (ctx.args + ["whatsapp", "usa"])[:2]
    data = await asyncio.to_thread(plugg, "GET", f"/operators?country={country}&service={service}")
    ops = data.get("operators") or []
    if not ops:
        await update.message.reply_text("No numbers for that right now.")
        return
    best = next((o for o in ops if o.get("recommended")), ops[0])
    shown = round(float(best.get("price_ngn", 0)) * MARKUP)
    await update.message.reply_text(f"{service} {country}: NGN {shown:,}")


async def buy(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if ALLOWED and update.effective_user.id not in ALLOWED:
        await update.message.reply_text("Please pay first, then an admin will let you buy.")
        return
    service, country = (ctx.args + ["whatsapp", "usa"])[:2]
    res = await asyncio.to_thread(plugg, "POST", "/orders", json={"service": service, "country": country})
    if not res.get("ok"):
        await update.message.reply_text(res["error"]["message"])
        return
    order = res["order"]
    await update.message.reply_text(f"Your number: {order['phone']}\nWaiting for the code (up to 15 minutes)...")
    for _ in range(180):
        await asyncio.sleep(5)
        o = (await asyncio.to_thread(plugg, "GET", f"/orders/{order['id']}"))["order"]
        if o.get("code"):
            await update.message.reply_text(f"Code: {o['code']}")
            return
        if o["status"] != "waiting":
            break
    await asyncio.to_thread(plugg, "POST", f"/orders/{order['id']}/cancel")
    await update.message.reply_text("No code came, so this number was cancelled. Try /buy again or another country.")


def main():
    app = Application.builder().token(os.environ["TELEGRAM_TOKEN"]).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("price", price))
    app.add_handler(CommandHandler("buy", buy, block=False))
    app.run_polling()


if __name__ == "__main__":
    main()
