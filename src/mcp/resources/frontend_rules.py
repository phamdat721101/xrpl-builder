FRONTEND_CODING_RULES = {
    "name": "XRPL Frontend Coding Rules",
    "description": "Guidelines for Next.js frontend with XRPL wallet integration",
    "framework": "Next.js",
    "native_xrpl": {
        "sdk": "xrpl.js",
        "pattern": "Client connect → autofill → wallet.sign → submitAndWait",
    },
    "evm_sidechain": {
        "sdk": "wagmi + viem",
        "chain_config": '''export const xrplEvm = defineChain({
  id: 1440002, name: "XRPL EVM", network: "xrpl-evm",
  nativeCurrency: { name: "XRP", symbol: "XRP", decimals: 18 },
  rpcUrls: { default: { http: ["https://rpc.xrplevm.org"] } },
});''',
    },
    "wallet_integration": {
        "xumm": "xumm-sdk — mobile QR-based signing for native XRPL",
        "metamask": "wagmi useConnect — for XRPL EVM sidechain",
        "keplr": "@keplr-wallet/types — for IBC-connected XRPL EVM",
        "gemwallet": "@nicholasgasior/gw-api — browser extension for native XRPL",
    },
}
