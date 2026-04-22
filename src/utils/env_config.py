"""XRPL network config and env template generation."""

import os

XRPL_NETWORKS = {
    "mainnet": {"rpc": "wss://xrplcluster.com", "chain_id": None},
    "testnet": {"rpc": "wss://s.altnet.rippletest.net:51233", "chain_id": None},
    "devnet": {"rpc": "wss://s.devnet.rippletest.net:51233", "chain_id": None},
    "evm_mainnet": {"rpc": "https://rpc.xrplevm.org", "chain_id": 1440002},
    "evm_testnet": {"rpc": "https://rpc.testnet.xrplevm.org", "chain_id": 1440001},
    "hooks_testnet": {"rpc": "wss://hooks-testnet-v3.xrpl-labs.com", "chain_id": None},
}

_COMPONENT_VARS = {
    "contract": ["XRPL_NETWORK=testnet", "XRPL_WALLET_SEED=", "XRPL_EVM_PRIVATE_KEY="],
    "backend": ["XRPL_NETWORK=mainnet", "XRPL_API_PORT=3000", "DATABASE_URL="],
    "frontend": ["NEXT_PUBLIC_XRPL_NETWORK=testnet", "NEXT_PUBLIC_API_URL=http://localhost:3000"],
    "indexer": ["XRPL_NETWORK=mainnet", "XRPL_SUBSCRIBE_STREAMS=transactions", "DATABASE_URL="],
    "bridge": ["XRPL_NETWORK=mainnet", "XRPL_EVM_NETWORK=evm_mainnet", "BRIDGE_OPERATOR_KEY="],
}


def get_network(name: str = None) -> dict:
    name = name or os.getenv("XRPL_NETWORK", "testnet")
    return XRPL_NETWORKS.get(name, XRPL_NETWORKS["testnet"])


def generate_env_template(components: list[str] = None) -> str:
    components = components or ["contract"]
    lines = ["# XRPL Environment Config", ""]
    for comp in components:
        if comp in _COMPONENT_VARS:
            lines.append(f"# {comp.upper()}")
            lines.extend(_COMPONENT_VARS[comp])
            lines.append("")
    return "\n".join(lines)
