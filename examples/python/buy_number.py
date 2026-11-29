"""Buy a virtual number with the Plugg API and wait for the SMS code.

Usage:  PLUGG_KEY=plg_live_xxx python buy_number.py whatsapp usa
Needs:  pip install requests
Docs:   https://pluggafrica.com/api
"""
import os
import sys
import time

import requests

API = "https://pluggafrica.com/api/v1"
KEY = os.environ.get("PLUGG_KEY")
if not KEY:
    sys.exit("Set PLUGG_KEY to your Plugg API key")
H = {"Authorization": "Bearer " + KEY}
service = sys.argv[1] if len(sys.argv) > 1 else "whatsapp"
country = sys.argv[2] if len(sys.argv) > 2 else "usa"

# 1. Check your balance
bal = requests.get(API + "/balance", headers=H, timeout=30).json()
print("Wallet:", bal)

# 2. Buy the number
buy = requests.post(API + "/orders", headers=H, json={"service": service, "country": country}, timeout=30).json()
if not buy.get("ok"):
    sys.exit("Could not buy: " + buy["error"]["message"])
order_id = buy["order"]["id"]
print("Number:", buy["order"]["phone"], "order", order_id, "price NGN", buy["order"]["price_ngn"])

# 3. Check every 5 seconds for up to 15 minutes
for _ in range(180):
    time.sleep(5)
    order = requests.get(f"{API}/orders/{order_id}", headers=H, timeout=30).json()["order"]
    if order.get("code"):
        print("Code:", order["code"])
        sys.exit(0)
    if order["status"] != "waiting":
        print("Order is", order["status"], "- money is back in your wallet.")
        sys.exit(0)

# 4. No code: cancel, the money goes back to the wallet
requests.post(f"{API}/orders/{order_id}/cancel", headers=H, timeout=30)
print("No code came. Cancelled, money is back in your wallet.")
