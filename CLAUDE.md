# CLAUDE.md

## Project Overview

XRPLBuilder is an AI-powered development assistant for the XRPL ecosystem. It uses RAG to provide context-aware code generation for:

- **WASM smart contracts** (Rust → WASM on XRPL)
- **EVM contracts** (Solidity on XRPL EVM sidechain)
- **Native XRPL** (xrpl.js/xrpl-py transactions, AMM, DEX)
- **Hooks** (C-based transaction hooks)
- **Cross-chain bridging** (XChain, Axelar)
- **Full-stack dApps** (contracts + backend + frontend + indexer)

## Repository Structure

```
xrpl-builder/
├── src/
│   ├── mcp/                  # MCP server for IDE integration
│   │   ├── server.py         # Main MCP server (23 tools)
│   │   ├── tools/            # 23 MCP tools (M1-M5)
│   │   ├── resources/        # 15 static knowledge resources
│   │   └── prompts/          # 5 workflow templates
│   ├── embeddings/           # Vector DB and retrieval
│   ├── templates/            # Code generation templates
│   ├── rag/                  # RAG registry and CLI
│   ├── utils/                # Shared utilities
│   └── preprocessing/        # Text chunking and cleaning
├── scraper/                  # Data collection
├── data/                     # Raw/processed/embeddings
├── tests/                    # Test suites
└── scripts/                  # Utility scripts
```

## Development Commands

```bash
# Environment
conda activate xrplbuilder

# MCP Server
python -m src.mcp.server

# Test JSON-RPC
echo '{"id":1,"method":"tools/list"}' | python -m src.mcp.server

# Scraper
python -m scraper.run

# Preprocessing
python -m src.preprocessing.processor

# Tests
pytest tests/ -v

# Code quality
black . && ruff check .
```

## MCP Tools Reference (23 tools)

### M1: WASM Development (6)
| Tool | Purpose |
|------|---------|
| `get_wasm_context` | RAG retrieval for WASM docs/code |
| `generate_wasm_code` | Generate WASM contracts from prompts |
| `ask_wasm` | WASM Q&A and debugging |
| `generate_wasm_tests` | Generate WASM contract tests |
| `get_wasm_workflow` | Build/deploy/test workflow guidance |
| `validate_wasm_code` | Compile-check WASM code with fix guidance |

### M2: EVM Development (5)
| Tool | Purpose |
|------|---------|
| `generate_evm_code` | Generate Solidity for XRPL EVM sidechain |
| `ask_evm` | EVM sidechain Q&A |
| `get_evm_context` | RAG retrieval for EVM docs |
| `generate_evm_tests` | Generate Hardhat/Foundry tests |
| `deploy_evm_guide` | EVM deployment instructions |

### M3: Native XRPL (4)
| Tool | Purpose |
|------|---------|
| `generate_native_code` | Generate xrpl.js/xrpl-py code |
| `ask_native` | Native XRPL Q&A |
| `get_native_context` | RAG retrieval for native docs |
| `generate_hooks_code` | Generate XRPL Hooks in C |

### M4: Cross-Chain (3)
| Tool | Purpose |
|------|---------|
| `generate_bridge_code` | XRP bridging code (XChain) |
| `generate_ibc_code` | IBC/sidechain interop code |
| `ask_bridging` | Cross-chain bridging Q&A |

### M5: Orchestrator (5)
| Tool | Purpose |
|------|---------|
| `orchestrate_dapp` | Full dApp scaffolding |
| `orchestrate_hooks` | Hooks project scaffolding |
| `generate_backend` | NestJS/Express + xrpl.js backend |
| `generate_frontend` | Next.js + xrpl.js/wagmi frontend |
| `generate_indexer` | The Graph subgraph for EVM |

## XRPL Paradigm Rules

### WASM Contracts
- Target: `wasm32-unknown-unknown`
- Deploy via `ContractCreate` transaction
- Use `xrpl-wasm-stdlib` crate
- 64KB contract size limit
- No floating point operations

### EVM Sidechain
- Solidity 0.8.x on XRPL EVM sidechain
- Chain ID: 1440001 (testnet), 1440002 (devnet)
- Standard Hardhat/Foundry tooling
- Bridge XRP via XChain protocol

### Native XRPL
- Use xrpl.js (TS) or xrpl-py (Python)
- Transaction types: Payment, TrustSet, AMMCreate, AMMDeposit, OfferCreate, etc.
- AMM is native (no smart contract needed)
- DEX via OfferCreate/OfferCancel
- Escrow, PaymentChannels built-in

### Hooks (C)
- Transaction hooks in C
- Compile to WASM, deploy via SetHook
- Guard conditions for filtering
- Limited API surface (hook_api.h)

## Network Endpoints

| Network | WebSocket | Chain ID |
|---------|-----------|----------|
| XRPL Testnet | `wss://s.altnet.rippletest.net:51233` | — |
| XRPL Devnet | `wss://s.devnet.rippletest.net:51233` | — |
| XRPL Mainnet | `wss://xrplcluster.com` | — |
| EVM Testnet | `https://rpc.testnet.xrplevm.org` | 1440001 |
| EVM Devnet | `https://rpc.devnet.xrplevm.org` | 1440002 |

## Environment Variables

```env
OPENROUTER_API_KEY=your-api-key
OPENROUTER_MODEL=openai/gpt-oss-120b
BEDROCK_MODEL_ID=anthropic.claude-sonnet-4-20250514
```
