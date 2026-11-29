#!/usr/bin/env bash
# Buy a virtual number with the Plugg API, wait for the SMS code, cancel if none comes.
# Usage: PLUGG_KEY=plg_live_xxx ./buy-number.sh whatsapp usa
# Needs: curl and jq. Docs: https://pluggafrica.com/api
set -euo pipefail

API="https://pluggafrica.com/api/v1"
SERVICE="${1:-whatsapp}"
COUNTRY="${2:-usa}"
: "${PLUGG_KEY:?Set PLUGG_KEY to your Plugg API key}"
AUTH="Authorization: Bearer $PLUGG_KEY"

buy=$(curl -s -X POST "$API/orders" -H "$AUTH" -H "Content-Type: application/json" \
  -d "{\"service\":\"$SERVICE\",\"country\":\"$COUNTRY\"}")
if [ "$(echo "$buy" | jq -r .ok)" != "true" ]; then
  echo "Could not buy: $(echo "$buy" | jq -r .error.message)"; exit 1
fi
id=$(echo "$buy" | jq -r .order.id)
echo "Number: $(echo "$buy" | jq -r .order.phone)  (order $id, ₦$(echo "$buy" | jq -r .order.price_ngn))"

# Check every 5 seconds for up to 15 minutes
for _ in $(seq 1 180); do
  sleep 5
  o=$(curl -s "$API/orders/$id" -H "$AUTH")
  code=$(echo "$o" | jq -r '.order.code // empty')
  status=$(echo "$o" | jq -r .order.status)
  if [ -n "$code" ]; then echo "Code: $code"; exit 0; fi
  if [ "$status" != "waiting" ]; then echo "Order is $status. Money is back in your wallet."; exit 0; fi
done

curl -s -X POST "$API/orders/$id/cancel" -H "$AUTH" > /dev/null
echo "No code came. Cancelled, money is back in your wallet."
