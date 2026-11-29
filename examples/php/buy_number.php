<?php
// Buy a virtual number with the Plugg API and wait for the SMS code.
// Usage: PLUGG_KEY=plg_live_xxx php buy_number.php whatsapp usa
// Docs: https://pluggafrica.com/api

$api = "https://pluggafrica.com/api/v1";
$key = getenv("PLUGG_KEY");
if (!$key) { exit("Set PLUGG_KEY to your Plugg API key\n"); }
$service = $argv[1] ?? "whatsapp";
$country = $argv[2] ?? "usa";

function plugg($method, $path, $body = null) {
    global $api, $key;
    $ch = curl_init($api . $path);
    $opts = [
        CURLOPT_CUSTOMREQUEST => $method,
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_TIMEOUT => 30,
        CURLOPT_HTTPHEADER => ["Authorization: Bearer " . $key, "Content-Type: application/json"],
    ];
    if ($body !== null) { $opts[CURLOPT_POSTFIELDS] = json_encode($body); }
    curl_setopt_array($ch, $opts);
    $res = json_decode(curl_exec($ch), true);
    curl_close($ch);
    return $res;
}

// 1. Buy the number
$buy = plugg("POST", "/orders", ["service" => $service, "country" => $country]);
if (empty($buy["ok"])) { exit("Could not buy: " . $buy["error"]["message"] . "\n"); }
$id = $buy["order"]["id"];
echo "Number: " . $buy["order"]["phone"] . " (order $id)\n";

// 2. Check every 5 seconds for up to 15 minutes
for ($i = 0; $i < 180; $i++) {
    sleep(5);
    $order = plugg("GET", "/orders/" . $id)["order"];
    if (!empty($order["code"])) { exit("Code: " . $order["code"] . "\n"); }
    if ($order["status"] !== "waiting") { exit("Order is " . $order["status"] . ". Money is back in your wallet.\n"); }
}

// 3. No code: cancel, the money goes back to the wallet
plugg("POST", "/orders/" . $id . "/cancel");
echo "No code came. Cancelled, money is back in your wallet.\n";
