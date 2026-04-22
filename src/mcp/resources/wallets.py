WALLET_CONFIGS = {
    "name": "XRPL Wallet Configurations",
    "wallets": {
        "xumm": {
            "type": "mobile", "networks": ["xrpl_native"],
            "sdk": "xumm-sdk",
            "setup": "const xumm = new Xumm('api-key'); const payload = await xumm.payload.create({...});",
        },
        "gemwallet": {
            "type": "browser_extension", "networks": ["xrpl_native"],
            "sdk": "@nicholasgasior/gw-api",
            "setup": "import { isConnected, sendPayment } from '@nicholasgasior/gw-api';",
        },
        "crossmark": {
            "type": "browser_extension", "networks": ["xrpl_native"],
            "sdk": "@nicholasgasior/crossmark-sdk",
            "setup": "import sdk from '@nicholasgasior/crossmark-sdk';",
        },
        "metamask": {
            "type": "browser_extension", "networks": ["xrpl_evm"],
            "setup": "wagmi useConnect with injected connector; add XRPL EVM chain via wallet_addEthereumChain",
        },
        "keplr": {
            "type": "browser_extension", "networks": ["xrpl_evm_cosmos"],
            "sdk": "@keplr-wallet/types",
            "setup": "window.keplr.enable(chainId); const signer = window.getOfflineSigner(chainId);",
        },
    },
}
