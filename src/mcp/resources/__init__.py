"""MCP Resources for XRPLBuilder."""

from .wasm_rules import WASM_CODING_RULES
from .wasm_workflows import WASM_BUILD_WORKFLOW, WASM_DEPLOY_WORKFLOW, WASM_TEST_WORKFLOW
from .networks import NETWORK_CONFIGS
from .evm_rules import EVM_CODING_RULES
from .native_rules import NATIVE_CODING_RULES
from .hooks_rules import HOOKS_CODING_RULES
from .bridge_rules import BRIDGE_RULES
from .backend_rules import BACKEND_CODING_RULES
from .frontend_rules import FRONTEND_CODING_RULES
from .indexer_rules import INDEXER_CODING_RULES
from .wallets import WALLET_CONFIGS

SDK_VERSIONS = {
    "name": "XRPL SDK Versions",
    "sdks": {
        "xrpl.js": {"version": "3.1.0", "npm": "xrpl"},
        "xrpl-py": {"version": "2.6.0", "pypi": "xrpl-py"},
        "xrpl4j": {"version": "3.3.0", "maven": "org.xrpl:xrpl4j"},
        "xrpl-wasm-stdlib": {"version": "0.1.0", "crate": "xrpl-wasm-stdlib"},
        "wagmi": {"version": "2.12.0", "npm": "wagmi"},
        "viem": {"version": "2.21.0", "npm": "viem"},
        "hardhat": {"version": "2.22.0", "npm": "hardhat"},
        "foundry": {"version": "nightly", "install": "foundryup"},
    },
}

ENV_CONFIG = {
    "name": "XRPL dApp Environment Variables",
    "variables": {
        "XRPL_WS_URL": {"description": "XRPL WebSocket endpoint", "example": "wss://s.altnet.rippletest.net:51233"},
        "XRPL_NETWORK": {"description": "Network name", "example": "testnet"},
        "XRPL_EVM_RPC_URL": {"description": "XRPL EVM RPC endpoint", "example": "https://rpc.testnet.xrplevm.org"},
        "XRPL_EVM_CHAIN_ID": {"description": "EVM chain ID", "example": "1440001"},
        "PRIVATE_KEY": {"description": "Deployer private key (never commit)", "example": "0x..."},
        "XUMM_API_KEY": {"description": "Xumm API key for wallet integration", "example": "xxx-xxx"},
        "NEXT_PUBLIC_XRPL_NETWORK": {"description": "Frontend network config", "example": "testnet"},
    },
    "env_file_template": '''XRPL_WS_URL=wss://s.altnet.rippletest.net:51233
XRPL_NETWORK=testnet
XRPL_EVM_RPC_URL=https://rpc.testnet.xrplevm.org
XRPL_EVM_CHAIN_ID=1440001
PRIVATE_KEY=
XUMM_API_KEY=
NEXT_PUBLIC_XRPL_NETWORK=testnet''',
}

RESOURCES = {
    "xrpl://wasm/rules": {"name": "WASM Coding Rules", "description": "XRPL WASM smart contract patterns and constraints", "mimeType": "application/json", "content": WASM_CODING_RULES},
    "xrpl://wasm/workflow/build": {"name": "WASM Build Workflow", "description": "Build XRPL WASM contracts", "mimeType": "application/json", "content": WASM_BUILD_WORKFLOW},
    "xrpl://wasm/workflow/deploy": {"name": "WASM Deploy Workflow", "description": "Deploy WASM contracts via ContractCreate", "mimeType": "application/json", "content": WASM_DEPLOY_WORKFLOW},
    "xrpl://wasm/workflow/test": {"name": "WASM Test Workflow", "description": "Test XRPL WASM contracts", "mimeType": "application/json", "content": WASM_TEST_WORKFLOW},
    "xrpl://config/networks": {"name": "Network Configurations", "description": "XRPL network endpoints and chain configs", "mimeType": "application/json", "content": NETWORK_CONFIGS},
    "xrpl://evm/rules": {"name": "EVM Coding Rules", "description": "Solidity development on XRPL EVM sidechain", "mimeType": "application/json", "content": EVM_CODING_RULES},
    "xrpl://native/rules": {"name": "Native Coding Rules", "description": "Native XRPL development with xrpl.js", "mimeType": "application/json", "content": NATIVE_CODING_RULES},
    "xrpl://hooks/rules": {"name": "Hooks Coding Rules", "description": "XRPL Hooks development in C", "mimeType": "application/json", "content": HOOKS_CODING_RULES},
    "xrpl://bridge/rules": {"name": "Bridge Rules", "description": "Cross-chain bridging patterns for XRPL", "mimeType": "application/json", "content": BRIDGE_RULES},
    "xrpl://dapp/backend": {"name": "Backend Coding Rules", "description": "NestJS/Express + xrpl.js backend patterns", "mimeType": "application/json", "content": BACKEND_CODING_RULES},
    "xrpl://dapp/frontend": {"name": "Frontend Coding Rules", "description": "Next.js + xrpl.js/wagmi frontend patterns", "mimeType": "application/json", "content": FRONTEND_CODING_RULES},
    "xrpl://dapp/indexer": {"name": "Indexer Coding Rules", "description": "The Graph subgraph for XRPL EVM", "mimeType": "application/json", "content": INDEXER_CODING_RULES},
    "xrpl://dapp/wallets": {"name": "Wallet Configurations", "description": "XRPL wallet setup guides", "mimeType": "application/json", "content": WALLET_CONFIGS},
    "xrpl://config/sdkversions": {"name": "SDK Versions", "description": "Recommended XRPL SDK versions", "mimeType": "application/json", "content": SDK_VERSIONS},
    "xrpl://dapp/env": {"name": "Environment Configuration", "description": "Environment variable guide for XRPL dApps", "mimeType": "application/json", "content": ENV_CONFIG},
}

__all__ = ["RESOURCES"]
