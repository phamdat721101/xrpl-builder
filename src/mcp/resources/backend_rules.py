BACKEND_CODING_RULES = {
    "name": "XRPL Backend Coding Rules",
    "description": "Guidelines for NestJS/Express backend with xrpl.js",
    "frameworks": ["NestJS", "Express"],
    "xrpl_client_pattern": '''import { Client } from "xrpl";
const client = new Client(process.env.XRPL_WS_URL);
await client.connect();''',
    "websocket_subscription": '''await client.request({ command: "subscribe", streams: ["transactions"] });
client.on("transaction", (tx) => { /* handle */ });''',
    "transaction_submission": '''const prepared = await client.autofill(tx);
const signed = wallet.sign(prepared);
const result = await client.submitAndWait(signed.tx_blob);''',
    "best_practices": [
        "Use connection pooling for multiple XRPL clients",
        "Implement reconnection logic for WebSocket drops",
        "Validate all transaction results via meta.TransactionResult",
        "Store transaction hashes for audit trails",
        "Use environment variables for network URLs and secrets",
    ],
}
