"""Deployment guide for XRPL EVM Sidechain contracts."""

from typing import Any
from .base import BaseTool

NETWORKS = {
    "testnet": {
        "name": "XRPL EVM Testnet",
        "rpc": "https://rpc.testnet.xrplevm.org",
        "chainId": 1440001,
        "explorer": "https://explorer.testnet.xrplevm.org",
        "symbol": "XRP",
    },
    "mainnet": {
        "name": "XRPL EVM Mainnet",
        "rpc": "https://rpc.xrplevm.org",
        "chainId": 1440002,
        "explorer": "https://explorer.xrplevm.org",
        "symbol": "XRP",
    },
}

HARDHAT_STEPS = [
    "npm init -y && npm install --save-dev hardhat @nomicfoundation/hardhat-toolbox dotenv",
    "npx hardhat init  # Select TypeScript project",
    'echo \'PRIVATE_KEY=your_key_here\' > .env',
    "# Add XRPL EVM network to hardhat.config.ts (see network_config)",
    "npx hardhat compile",
    "npx hardhat run scripts/deploy.ts --network {network_key}",
    "# Verify: check explorer at {explorer}",
]

FOUNDRY_STEPS = [
    "curl -L https://foundry.paradigm.xyz | bash && foundryup",
    "forge init my-project && cd my-project",
    "forge build",
    "forge create --rpc-url {rpc} --private-key $PRIVATE_KEY src/Contract.sol:Contract",
    "# Verify: check explorer at {explorer}",
]


class DeployEvmGuideTool(BaseTool):
    """Generate step-by-step deployment guide for XRPL EVM Sidechain."""

    name = "deploy_evm_guide"
    description = "Get deployment instructions for XRPL EVM Sidechain contracts."
    input_schema = {
        "type": "object",
        "properties": {
            "framework": {"type": "string", "default": "hardhat", "enum": ["hardhat", "foundry"]},
            "network": {"type": "string", "default": "testnet", "enum": ["testnet", "mainnet"]},
        },
    }

    def execute(self, **kwargs) -> dict[str, Any]:
        framework = kwargs.get("framework", "hardhat")
        network = kwargs.get("network", "testnet")

        net_config = NETWORKS.get(network, NETWORKS["testnet"])
        network_key = "xrplEvmTestnet" if network == "testnet" else "xrplEvmMainnet"

        fmt = {"rpc": net_config["rpc"], "explorer": net_config["explorer"], "network_key": network_key}
        raw_steps = HARDHAT_STEPS if framework == "hardhat" else FOUNDRY_STEPS
        steps = [s.format(**fmt) for s in raw_steps]

        return {"steps": steps, "network_config": net_config}
