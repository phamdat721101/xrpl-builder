NETWORK_CONFIGS = {
    "networks": {
        "mainnet": {
            "name": "XRPL Mainnet", "type": "mainnet",
            "ws": "wss://xrplcluster.com", "rpc": "https://xrplcluster.com",
            "explorer": "https://livenet.xrpl.org",
        },
        "testnet": {
            "name": "XRPL Testnet", "type": "testnet",
            "ws": "wss://s.altnet.rippletest.net:51233",
            "rpc": "https://s.altnet.rippletest.net:51234",
            "explorer": "https://testnet.xrpl.org",
            "faucet": "https://faucet.altnet.rippletest.net/accounts",
        },
        "devnet": {
            "name": "XRPL Devnet", "type": "devnet",
            "ws": "wss://s.devnet.rippletest.net:51233",
            "rpc": "https://s.devnet.rippletest.net:51234",
            "explorer": "https://devnet.xrpl.org",
            "faucet": "https://faucet.devnet.rippletest.net/accounts",
        },
        "evm_mainnet": {
            "name": "XRPL EVM Mainnet", "type": "mainnet",
            "rpc": "https://rpc.xrplevm.org", "chain_id": 1440002,
            "explorer": "https://explorer.xrplevm.org",
            "native_currency": {"name": "XRP", "symbol": "XRP", "decimals": 18},
        },
        "evm_testnet": {
            "name": "XRPL EVM Testnet", "type": "testnet",
            "rpc": "https://rpc.testnet.xrplevm.org", "chain_id": 1440001,
            "explorer": "https://explorer.testnet.xrplevm.org",
            "native_currency": {"name": "XRP", "symbol": "XRP", "decimals": 18},
        },
        "hooks_testnet": {
            "name": "Hooks V3 Testnet", "type": "testnet",
            "ws": "wss://hooks-testnet-v3.xrpl-labs.com",
            "explorer": "https://hooks-testnet-v3-explorer.xrpl-labs.com",
        },
    },
}
