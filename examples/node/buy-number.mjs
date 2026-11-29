// Buy a virtual number with the Plugg API and wait for the SMS code.
// Node 18+ (built-in fetch), no packages needed.
// Usage: PLUGG_KEY=plg_live_xxx node buy-number.mjs whatsapp usa
// Docs: https://pluggafrica.com/api

const API = "https://pluggafrica.com/api/v1";
const KEY = process.env.PLUGG_KEY;
if (!KEY) throw new Error("Set PLUGG_KEY to your Plugg API key");
const H = { Authorization: "Bearer " + KEY, "Content-Type": "application/json" };
const [service = "whatsapp", country = "usa"] = process.argv.slice(2);

async function call(path, opts = {}) {
  const res = await fetch(API + path, { headers: H, ...opts });
  return res.json();
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// 1. Optional: see the lines and pick the recommended one
const ops = await call(`/operators?country=${country}&service=${service}`);
const best = (ops.operators || []).find((o) => o.recommended);
if (best) console.log("Recommended line:", best.operator ?? best.label, "price ₦" + (best.price_ngn ?? ""));

// 2. Buy the number
const buy = await call("/orders", { method: "POST", body: JSON.stringify({ service, country }) });
if (!buy.ok) throw new Error(buy.error.message);
console.log("Number:", buy.order.phone, "order", buy.order.id);

// 3. Check every 5 seconds for up to 15 minutes
for (let i = 0; i < 180; i++) {
  await sleep(5000);
  const { order } = await call("/orders/" + buy.order.id);
  if (order.code) { console.log("Code:", order.code); process.exit(0); }
  if (order.status !== "waiting") { console.log("Order is", order.status, "- money is back in your wallet."); process.exit(0); }
}

// 4. No code: cancel, the money goes back to the wallet
await call(`/orders/${buy.order.id}/cancel`, { method: "POST" });
console.log("No code came. Cancelled, money is back in your wallet.");
