EVM_CODING_RULES = {
    "name": "XRPL EVM Coding Rules",
    "description": "Guidelines for Solidity development on XRPL EVM sidechain",
    "solidity": {
        "max_version": "0.8.24",
        "evm_fork": "Paris",
        "native_gas_token": "XRP",
    },
    "chain_ids": {"mainnet": 1440002, "testnet": 1440001},
    "metamask_config": {
        "mainnet": {"chainId": "0x15F902", "rpcUrls": ["https://rpc.xrplevm.org"], "chainName": "XRPL EVM"},
        "testnet": {"chainId": "0x15F901", "rpcUrls": ["https://rpc.testnet.xrplevm.org"], "chainName": "XRPL EVM Testnet"},
        "nativeCurrency": {"name": "XRP", "symbol": "XRP", "decimals": 18},
    },
    "hardhat_config": '''module.exports = {
  solidity: "0.8.24",
  networks: {
    xrplEvm: { url: "https://rpc.xrplevm.org", chainId: 1440002, accounts: [process.env.PRIVATE_KEY] },
    xrplEvmTestnet: { url: "https://rpc.testnet.xrplevm.org", chainId: 1440001, accounts: [process.env.PRIVATE_KEY] },
  },
};''',
    "foundry_config": '''[profile.default]
solc_version = "0.8.24"
evm_version = "paris"

[rpc_endpoints]
xrpl_evm = "https://rpc.xrplevm.org"
xrpl_evm_testnet = "https://rpc.testnet.xrplevm.org"''',
}
