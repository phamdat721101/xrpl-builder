NATIVE_CODING_RULES = {
    "name": "XRPL Native Coding Rules",
    "description": "Guidelines for native XRPL development with xrpl.js",
    "sdk": "xrpl.js",
    "transaction_types": [
        "Payment", "OfferCreate", "OfferCancel", "TrustSet",
        "AMMCreate", "AMMDeposit", "AMMWithdraw", "AMMVote", "AMMBid",
        "NFTokenMint", "NFTokenBurn", "NFTokenCreateOffer", "NFTokenAcceptOffer",
        "EscrowCreate", "EscrowFinish", "EscrowCancel",
        "PaymentChannelCreate", "PaymentChannelClaim", "PaymentChannelFund",
        "CheckCreate", "CheckCash", "CheckCancel",
        "AccountSet", "SetRegularKey", "SignerListSet",
    ],
    "wallet_setup": {
        "from_seed": "const wallet = Wallet.fromSeed('sEdXXX...');",
        "generate": "const wallet = Wallet.generate();",
        "from_faucet": "const { wallet } = await client.fundWallet();",
        "xumm": "Use xumm-sdk for mobile wallet signing",
        "gemwallet": "Use @nicholasgasior/gw-api for browser extension signing",
    },
    "connection": '''const client = new Client("wss://s.altnet.rippletest.net:51233");
await client.connect();
// ... transactions ...
await client.disconnect();''',
    "submit_pattern": '''const prepared = await client.autofill(tx);
const signed = wallet.sign(prepared);
const result = await client.submitAndWait(signed.tx_blob);''',
}
