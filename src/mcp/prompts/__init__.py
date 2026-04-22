"""MCP Prompts for XRPLBuilder — 5 XRPL workflow templates."""

PROMPTS = {
    "build-wasm-contract": {
        "name": "Build WASM Contract",
        "description": "Step-by-step XRPL WASM contract build workflow",
        "arguments": [
            {"name": "contract_name", "description": "Name of the contract to build", "required": True},
            {"name": "features", "description": "Contract features (e.g. escrow, AMM, token)", "required": False},
        ],
        "template": """# Build XRPL WASM Contract: {contract_name}

## Features: {features}

## Steps
1. Scaffold project: `cargo new --lib {contract_name}`
2. Add xrpl-wasm-stdlib dependency to Cargo.toml
3. Implement contract logic in src/lib.rs
4. Build: `cargo build --target wasm32-unknown-unknown --release`
5. Optimize: `wasm-opt -Oz target/wasm32-unknown-unknown/release/{contract_name}.wasm -o {contract_name}.wasm`
6. Deploy via ContractCreate transaction using xrpl.js

Use `get_wasm_context` for patterns and `validate_wasm_code` to check compilation.""",
    },
    "deploy-evm-contract": {
        "name": "Deploy EVM Contract",
        "description": "Deploy Solidity contract to XRPL EVM sidechain",
        "arguments": [
            {"name": "network", "description": "Target network (testnet, devnet, mainnet)", "required": True},
            {"name": "contract_type", "description": "Contract type (erc20, erc721, custom)", "required": False},
        ],
        "template": """# Deploy EVM Contract to XRPL EVM Sidechain

## Network: {network}
## Contract Type: {contract_type}

## Steps
1. Configure Hardhat/Foundry for XRPL EVM (chain ID 1440001 testnet)
2. Set RPC URL: `https://rpc.testnet.xrplevm.org`
3. Compile contract: `npx hardhat compile` or `forge build`
4. Deploy: `npx hardhat run scripts/deploy.ts --network xrpl_evm`
5. Verify on explorer: `https://explorer.testnet.xrplevm.org`

Use `deploy_evm_guide` for detailed network-specific instructions.""",
    },
    "create-amm": {
        "name": "Create AMM",
        "description": "Create native XRPL AMM pool using xrpl.js",
        "arguments": [
            {"name": "token_pair", "description": "Token pair (e.g. XRP/USD, XRP/EUR)", "required": True},
            {"name": "initial_amount", "description": "Initial liquidity amount", "required": False},
        ],
        "template": """# Create XRPL AMM Pool: {token_pair}

## Initial Amount: {initial_amount}

## Steps
1. Connect to XRPL via xrpl.js WebSocket client
2. Check if AMM already exists: `AMMInfo` request
3. Create TrustLine for issued currency if needed
4. Submit `AMMCreate` transaction with both assets
5. Verify pool creation with `AMMInfo`
6. Optionally deposit more liquidity with `AMMDeposit`

Use `generate_native_code` with prompt "AMM create {token_pair}" for ready code.""",
    },
    "bridge-xrp": {
        "name": "Bridge XRP",
        "description": "Bridge XRP between XRPL mainchain and EVM sidechain",
        "arguments": [
            {"name": "direction", "description": "Bridge direction (xrpl-to-evm, evm-to-xrpl)", "required": True},
            {"name": "amount", "description": "Amount to bridge", "required": False},
        ],
        "template": """# Bridge XRP: {direction}

## Amount: {amount}

## Steps
### XRPL → EVM
1. Connect to XRPL mainchain via xrpl.js
2. Submit XChainCreateClaimID on destination chain
3. Submit XChainCommit on source chain with claim ID
4. Wait for attestation from witness servers
5. Submit XChainClaim on destination chain

### EVM → XRPL
1. Connect to EVM sidechain via viem/ethers
2. Call bridge contract to initiate transfer
3. Wait for attestation
4. Claim on XRPL side

Use `generate_bridge_code` for implementation details.""",
    },
    "scaffold-dapp": {
        "name": "Scaffold dApp",
        "description": "Full XRPL dApp scaffolding with all components",
        "arguments": [
            {"name": "app_name", "description": "Name of the dApp", "required": True},
            {"name": "components", "description": "Components: contract,backend,frontend,indexer", "required": False},
            {"name": "paradigm", "description": "XRPL paradigm: wasm, evm, native, hooks", "required": False},
        ],
        "template": """# Scaffold XRPL dApp: {app_name}

## Components: {components}
## Paradigm: {paradigm}

## Project Structure
```
{app_name}/
├── contracts/     # Smart contracts ({paradigm})
├── backend/       # NestJS/Express API
├── frontend/      # Next.js + xrpl.js/wagmi
├── indexer/       # The Graph subgraph (EVM only)
└── scripts/       # Deploy and setup scripts
```

## Steps
1. Use `orchestrate_dapp` to generate full scaffold
2. Configure environment variables (see xrpl://dapp/env resource)
3. Deploy contracts to testnet
4. Start backend and frontend
5. Connect wallet (Xumm/MetaMask depending on paradigm)

Use `orchestrate_dapp` with your requirements for one-command scaffolding.""",
    },
}

__all__ = ["PROMPTS"]
