BRIDGE_RULES = {
    "name": "XRPL Bridge Rules",
    "description": "Cross-chain bridging patterns for XRPL ecosystem",
    "axelar": {
        "description": "Axelar GMP for XRPL EVM cross-chain messaging",
        "gateway_pattern": '''const tx = await gateway.callContract(destChain, destAddress, payload, { value: gasFee });''',
        "gas_service": "AxelarGasService for cross-chain gas payment",
    },
    "ibc": {
        "description": "IBC channels for Cosmos-connected XRPL EVM",
        "transfer_pattern": "MsgTransfer with source_port, source_channel, token, receiver, timeout",
    },
    "wormhole": {
        "description": "Wormhole for broad cross-chain connectivity",
        "pattern": "publishMessage → getVAA → completeTransfer",
    },
    "xrpl_bridge": {
        "description": "Native XRPL-to-XRPL EVM bridge",
        "flow": ["Lock XRP on XRPL mainnet", "Mint wrapped XRP on EVM sidechain", "Burn to unlock"],
    },
    "confirmation_tracking": {
        "xrpl_native": "Validated ledger (4-5 seconds)",
        "evm_sidechain": "Block confirmations (~2 seconds)",
        "cross_chain": "Varies by bridge (minutes to hours)",
    },
}
