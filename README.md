# XRPLBuilder

AI-powered development assistant for the XRPL ecosystem. Provides 23 MCP tools for building WASM contracts, EVM smart contracts, native XRPL features, Hooks, cross-chain bridges, and full-stack dApps.

## Architecture

```mermaid
graph TD
    A[MCP Client / IDE] --> B[MCP Server]
    B --> C[23 MCP Tools]
    C --> D[RAG Pipeline]
    D --> E[Vector DB / Embeddings]
    C --> F[Templates]
    C --> G[LLM - Bedrock / OpenRouter]
```

**5 Layers:**
1. **MCP Server** — JSON-RPC stdio transport, tool/resource/prompt dispatch
2. **Tools** — 23 tools across 5 milestones (WASM, EVM, Native, Cross-Chain, Orchestrator)
3. **RAG Pipeline** — Retrieval-augmented generation with hybrid reranking
4. **Embeddings** — ChromaDB vector store with pre-built XRPL documentation embeddings
5. **Templates** — Curated starter code for all XRPL paradigms

## Quick Start

```bash
# Clone and setup
git clone https://github.com/xrplbuilder/xrpl-builder.git
cd xrpl-builder
conda env create -f environment.yml
conda activate xrplbuilder
pip install -e '.[dev]'

# Configure
cp .env.example .env
# Edit .env with your API keys

# Run MCP server
python -m src.mcp.server
```

### Claude Desktop / Cursor

Add to your MCP config:
```json
{
  "mcpServers": {
    "xrplbuilder": {
      "command": "python",
      "args": ["-m", "src.mcp.server"],
      "cwd": "/path/to/xrpl-builder"
    }
  }
}
```

## Tools

| # | Tool | Milestone | Description |
|---|------|-----------|-------------|
| 1 | `get_wasm_context` | M1: WASM | Retrieve XRPL WASM documentation context |
| 2 | `generate_wasm_code` | M1: WASM | Generate WASM smart contract code |
| 3 | `ask_wasm` | M1: WASM | Q&A about XRPL WASM development |
| 4 | `generate_wasm_tests` | M1: WASM | Generate tests for WASM contracts |
| 5 | `get_wasm_workflow` | M1: WASM | Get WASM build/deploy workflows |
| 6 | `validate_wasm_code` | M1: WASM | Validate WASM contract code |
| 7 | `generate_evm_code` | M2: EVM | Generate EVM Sidechain contracts |
| 8 | `ask_evm` | M2: EVM | Q&A about XRPL EVM Sidechain |
| 9 | `get_evm_context` | M2: EVM | Retrieve EVM documentation context |
| 10 | `generate_evm_tests` | M2: EVM | Generate EVM contract tests |
| 11 | `deploy_evm_guide` | M2: EVM | EVM deployment guidance |
| 12 | `generate_native_code` | M3: Native | Generate native XRPL code (xrpl.js/xrpl-py) |
| 13 | `ask_native` | M3: Native | Q&A about native XRPL features |
| 14 | `get_native_context` | M3: Native | Retrieve native XRPL docs context |
| 15 | `generate_hooks_code` | M3: Native | Generate XRPL Hooks (C) code |
| 16 | `generate_bridge_code` | M4: Cross-Chain | Generate Axelar bridge code |
| 17 | `generate_ibc_code` | M4: Cross-Chain | Generate IBC transfer code |
| 18 | `ask_bridging` | M4: Cross-Chain | Q&A about cross-chain bridging |
| 19 | `orchestrate_dapp` | M5: Orchestrator | Scaffold full-stack XRPL dApps |
| 20 | `orchestrate_hooks` | M5: Orchestrator | Scaffold Hooks projects |
| 21 | `generate_backend` | M5: Orchestrator | Generate backend services |
| 22 | `generate_frontend` | M5: Orchestrator | Generate frontend dApps |
| 23 | `generate_indexer` | M5: Orchestrator | Generate The Graph subgraphs |

## Data Sources

- **XRPL Documentation** — xrpl.org docs, tutorials, references
- **XRPL WASM** — XLS-0101 spec, WASM SDK docs
- **EVM Sidechain** — XRPL EVM docs, Solidity patterns
- **Hooks** — XRPL Hooks documentation, C API reference
- **Cross-Chain** — Axelar SDK docs, IBC specs

## Development

```bash
# Lint
ruff check .

# Test
pytest tests/ -v

# Scrape docs
python -m scraper.run

# Build embeddings
python -m src.preprocessing.processor
```

## License

MIT
