# XRPLBuilder — Full Implementation Plan

**Date:** 2026-04-22
**Status:** Confirmed
**Author:** Planning Agent + Human Review
**Based on:** ARBuilder architecture analysis + XRPL ecosystem research

---

## Table of Contents

- [Problem Statement](#problem-statement)
- [Requirements](#requirements)
- [Background / Research Findings](#background--research-findings)
- [Proposed Solution](#proposed-solution)
- [Milestone Mapping](#milestone-mapping)
- [Task Breakdown](#task-breakdown)
  - [Task 1: Project Scaffolding & Data Source Registry](#task-1-project-scaffolding--data-source-registry)
  - [Task 2: Data Pipeline — Scraper + Processor + Embedder](#task-2-data-pipeline--scraper--processor--embedder)
  - [Task 3: Template Library — XRPL WASM Contracts (M1)](#task-3-template-library--xrpl-wasm-contracts-m1)
  - [Task 4: Template Library — EVM Sidechain (M2) + Native XRPL (M3)](#task-4-template-library--evm-sidechain-m2--native-xrpl-m3)
  - [Task 5: Template Library — Cross-Chain (M4) + Full dApp (M5)](#task-5-template-library--cross-chain-m4--full-dapp-m5)
  - [Task 6: MCP Tools — M1 WASM Contract Tools (6 tools)](#task-6-mcp-tools--m1-wasm-contract-tools-6-tools)
  - [Task 7: MCP Tools — M2 EVM + M3 Native + M4 Cross-Chain Tools](#task-7-mcp-tools--m2-evm--m3-native--m4-cross-chain-tools)
  - [Task 8: MCP Tools — M5 Full dApp Orchestrator](#task-8-mcp-tools--m5-full-dapp-orchestrator)
  - [Task 9: MCP Server + Local stdio Integration](#task-9-mcp-server--local-stdio-integration)
  - [Task 10: Hosted SaaS — Cloudflare Workers Deployment](#task-10-hosted-saas--cloudflare-workers-deployment)
  - [Task 11: CI/CD, Testing, and Documentation](#task-11-cicd-testing-and-documentation)

---

## Problem Statement

The XRPL ecosystem is undergoing a massive expansion — native WASM smart contracts (XLS-0101/0102), EVM Sidechain (Cosmos SDK, launched mainnet June 2025), and Hooks (C/WASM on Xahau) — but there is **no AI-powered developer assistant** that understands all three paradigms and can generate production-ready code from natural language.

New builders face a **fragmented documentation landscape** across:
- `xrpl.org` — Native XRPL features (DEX, AMM, NFTokens, escrow, payment channels)
- `docs.xrplevm.org` — EVM Sidechain (Solidity, Cosmos SDK, Axelar bridge)
- `hooks.xrpl.org` / `xrpl-hooks.readme.io` — Hooks (C/WASM on Xahau)
- `github.com/ripple/xrpl-wasm-stdlib` — Native WASM smart contracts (Rust, XLS-0101/0102)
- Dozens of GitHub repos across XRPLF, Ripple, XRPL-Labs, and Peersyst orgs

**XRPLBuilder** solves this by replicating ARBuilder's proven RAG + MCP + template architecture for the entire Ripple/XRPL ecosystem, giving builders a single AI assistant that understands all XRPL development paradigms.

---

## Requirements

1. **Support all 3 XRPL smart contract paradigms:**
   - Native WASM contracts (Rust via `xrpl-wasm-stdlib`) — XLS-0101/0102
   - EVM Sidechain (Solidity via Cosmos SDK chain) — `docs.xrplevm.org`
   - Hooks (C/WASM on Xahau) — `hooks.xrpl.org`

2. **Support native XRPL features:**
   - DEX, AMM, NFTokens, escrow, payment channels, Multi-Purpose Tokens (MPTs)
   - Via `xrpl.js` (TypeScript) and `xrpl-py` (Python)

3. **Full-stack dApp generation:**
   - Contracts (WASM/EVM/Hooks) + backend (NestJS/Express) + frontend (Next.js) + indexer

4. **Cross-chain bridging:**
   - XRPL ↔ EVM Sidechain (Axelar + IBC)
   - XRPL EVM ↔ Cosmos ecosystem (IBC)
   - XRPL ↔ Ethereum (Wormhole)

5. **Dual distribution:**
   - Self-hosted MCP server (stdio) for Cursor / VS Code / Claude Desktop
   - Hosted SaaS on Cloudflare Workers (`xrplbuilder.app`)

6. **RAG knowledge base:**
   - Official + community sources
   - Auto-refreshed every 6 hours via cron
   - Version-aware retrieval (xrpl-wasm-stdlib version, xrpl.js version, Solidity compiler version)

---

## Background / Research Findings

### 1. XRPL Native WASM Contracts (XLS-0101 / XLS-0102)

- **Status:** Draft standard (XLS-0101 published 2025-07-28)
- **Authors:** Mayukha Vadari (@mvadari), Denis Angell (@dangell7) at Ripple
- **SDK:** `ripple/xrpl-wasm-stdlib` — Rust library (92 commits, active development)
  - GitHub: https://github.com/ripple/xrpl-wasm-stdlib
  - Contains: stdlib, examples, e2e-tests, tools, UI
- **Architecture:**
  - Contracts live on **pseudo-accounts** (cryptographically impossible to have keys for)
  - Triggered via `ContractCall` transaction (calls a specific function with parameters)
  - Contract can modify its own state (`ContractData`) or submit XRPL transactions
  - ABI stored **on-chain** (human-readable, unlike EVM)
  - `ContractSource` ledger entry enables code deduplication across contracts
- **Transaction types:** `ContractCreate`, `ContractCall`, `ContractModify`, `ContractDelete`, `ContractUserDelete`, `ContractClawback`
- **RPC methods:** `contract_info`, `event_history`
- **Subscriptions:** `eventEmitted`
- **XLS-0102:** Defines the WASM VM specification — sandboxed execution, language-agnostic (Rust, C, AssemblyScript, etc.)
- **Direct analog to Arbitrum Stylus:** Both are Rust → WASM smart contract systems

### 2. XRPL EVM Sidechain

- **Status:** Mainnet launched June 30, 2025 (~1,400 contracts deployed in week 1)
- **Developer:** Peersyst Technology in partnership with Ripple
- **Architecture:**
  - **Sovereign Layer-1 blockchain** (NOT an L2)
  - Built on **Cosmos SDK** + **CometBFT** (formerly Tendermint Core)
  - Full EVM compatibility — XRP as native gas token
  - Currently **Paris fork** (Solidity ≤0.8.24), migrating to **Prague fork** (Solidity 0.8.30)
  - **Proof-of-Authority (PoA)** consensus (progressive decentralization planned)
  - ~5 second block finality (deterministic, no rollbacks)
- **Tooling:** Remix, Hardhat, Foundry, MetaMask, Keplr
- **Interoperability:**
  - **Axelar Bridge** — XRP and asset bridging + General Message Passing (GMP) for cross-chain contract calls
  - **IBC** — Inter-Blockchain Communication with Cosmos Hub, Osmosis, Elys, Noble, Injective, etc.
  - **Wormhole** — Integration announced for broader cross-chain connectivity
- **Documentation:** https://docs.xrplevm.org
- **RPC:** Standard Ethereum JSON-RPC endpoints
- **Repos:** https://github.com/xrplevm

### 3. XRPL Hooks

- **Status:** Testnet (Xahau sidechain by XRPL Labs)
- **Language:** C compiled to WASM
- **Architecture:**
  - Small, efficient WASM modules defined on an XRPL account
  - Execute **before and/or after** XRPL transactions
  - Two required functions: `hook()` (before) and `cbak()` (callback after)
  - No other functions allowed — all computation via macros
  - Computational restrictions for predictable runtime
- **Tooling:**
  - **Hooks Builder** — Browser-based IDE (develop, test, debug, deploy)
  - WebAssembly-based, no installs required
  - Built-in code hinting and docs
  - Save and share via Gist
- **Documentation:** https://xrpl-hooks.readme.io
- **Website:** https://hooks.xrpl.org
- **GitHub:** https://github.com/XRPL-Labs/xrpld-hooks

### 4. XRPL SDKs

| Language | Library | Stars | GitHub |
|----------|---------|-------|--------|
| JavaScript/TypeScript | `xrpl.js` | 1.2k | https://github.com/XRPLF/xrpl.js |
| Python | `xrpl-py` | — | https://github.com/XRPLF/xrpl-py |
| Rust | `xrpl-rust` | — | https://github.com/sephynox/xrpl-rust |
| Go | `xrpl-go` | — | (XRPLF) |
| Rust (WASM stdlib) | `xrpl-wasm-stdlib` | 13 | https://github.com/ripple/xrpl-wasm-stdlib |
| Rust (SDK) | `xrpl-sdk-rust` | — | https://github.com/gmosx/xrpl-sdk-rust |

### 5. Data Sources for RAG Knowledge Base

**M1 — WASM Contracts (Rust):**
| Source | Type | URL |
|--------|------|-----|
| XLS-0101 Smart Contracts spec | documentation | https://xls.xrpl.org/xls/XLS-0101-smart-contracts.html |
| XLS-0102 WASM VM spec | documentation | https://xls.xrpl.org/xls/XLS-0102-wasm-vm.html |
| xrpl-wasm-stdlib | github | https://github.com/ripple/xrpl-wasm-stdlib |
| xrpl-wasm-stdlib examples | github | https://github.com/ripple/xrpl-wasm-stdlib/tree/main/examples |
| xrpl-wasm-stdlib docs | github | https://github.com/ripple/xrpl-wasm-stdlib/tree/main/docs |

**M2 — EVM Sidechain (Solidity):**
| Source | Type | URL |
|--------|------|-----|
| XRPL EVM Introduction | documentation | https://docs.xrplevm.org/pages/users/introduction/what-is-the-xrplevm |
| Deploy Smart Contract | documentation | https://docs.xrplevm.org/pages/developers/interacting-with-evm/deploy-the-smart-contract |
| XRPL EVM Developer docs (all) | documentation | https://docs.xrplevm.org/pages/developers |
| Axelar GMP for XRPL EVM | documentation | https://docs.xrplevm.org/pages/bridge/general-message-passing |
| XRPL EVM Node repo | github | https://github.com/xrplevm/node |
| Peersyst XRPL EVM repos | github | https://github.com/xrplevm |
| Ripple EVM Sidechain docs | documentation | https://opensource.ripple.com/docs/evm-sidechain/intro-to-evm-sidechain/ |

**M3 — Native XRPL (xrpl.js / xrpl-py):**
| Source | Type | URL |
|--------|------|-----|
| XRPL Developer Tutorials | documentation | https://xrpl.org/docs/tutorials/how-tos |
| Create an AMM | documentation | https://xrpl.org/docs/tutorials/javascript/amm/create-an-amm |
| Use Payment Channels | documentation | https://xrpl.org/docs/tutorials/how-tos/use-specialized-payment-types/use-payment-channels/ |
| Send Fungible Token Escrows | documentation | https://xrpl.org/docs/tutorials/payments/send-fungible-token-escrows |
| Client Libraries reference | documentation | https://xrpl.org/docs/references/client-libraries |
| Software Ecosystem | documentation | https://xrpl.org/docs/introduction/software-ecosystem/ |
| xrpl.js | github | https://github.com/XRPLF/xrpl.js |
| xrpl-py | github | https://github.com/XRPLF/xrpl-py |
| xrpl-dev-portal | github | https://github.com/XRPLF/xrpl-dev-portal |
| xrpl-rust | github | https://github.com/sephynox/xrpl-rust |

**M4 — Cross-Chain (Axelar / IBC / Wormhole):**
| Source | Type | URL |
|--------|------|-----|
| Axelar XRPL EVM docs | documentation | https://docs.axelar.dev/validator/external-chains/xrpl-evm/ |
| Axelar GMP | documentation | https://docs.xrplevm.org/pages/bridge/general-message-passing |
| Transfer XRP with Axelar | documentation | https://docs.xrplevm.org/pages/users/using-the-bridge/transfer-xrp-with-axelar |
| Transfer ERC20 with Axelar | documentation | https://docs.xrplevm.org/pages/users/using-the-bridge/transfer-erc20-with-axelar |
| IBC Transfers | documentation | https://docs.xrplevm.org/pages/users/sending-xrp-through-ibc |

**Hooks (C/WASM):**
| Source | Type | URL |
|--------|------|-----|
| Hooks documentation | documentation | https://xrpl-hooks.readme.io |
| Hooks website | documentation | https://hooks.xrpl.org |
| Compiling Hooks | documentation | https://xrpl-hooks.readme.io/docs/compiling-hooks |
| xrpld-hooks | github | https://github.com/XRPL-Labs/xrpld-hooks |
| Hooks Builder | tool | https://hooks-builder.xrpl.org |

**Community:**
| Source | Type | URL |
|--------|------|-----|
| XRPL Developer Resources | documentation | https://xrpl.to/insights/xrpl-developer-resources |
| XRPL Smart Contracts Guide | documentation | https://xrpl.to/insights/xrpl-smart-contracts-hooks-guide |
| Exploring Hooks (Rumblefish) | blog | https://www.rumblefish.dev/blog/post/the-xrpl-hooks/ |
| XRPL EVM Rise blog | blog | https://www.xrplevm.org/blog/the-rise-of-the-xrpl-evm-sidechain |
| Expanding XRPL with EVM | blog | https://www.xrplevm.org/blog/expanding-the-potential-of-xrpl-with-the-xrpl-evm |

---

## Proposed Solution

Fork ARBuilder's proven 5-layer architecture and adapt each layer for the XRPL ecosystem. XRPLBuilder will be an AI-powered MCP (Model Context Protocol) server that turns natural language prompts into production-ready XRPL ecosystem code — WASM smart contracts, EVM Sidechain dApps, native XRPL integrations, Hooks, and cross-chain bridges — powered by a RAG pipeline trained on curated XRPL documentation and GitHub repos.

### Architecture Diagram

```mermaid
graph TB
    subgraph "Layer 1: Data Collection"
        S1[Web Scraper<br/>xrpl.org, docs.xrplevm.org<br/>hooks.xrpl.org, xrpl-hooks.readme.io] --> RAW[Raw Data]
        S2[GitHub Scraper<br/>XRPLF/*, ripple/*<br/>XRPL-Labs/*, xrplevm/*] --> RAW
        S3[sources.json<br/>XRPL Source Registry<br/>50+ curated sources] -.-> S1
        S3 -.-> S2
    end

    subgraph "Layer 2: Processing Pipeline"
        RAW --> CL[Cleaner<br/>text normalization]
        CL --> CH[Chunker<br/>512 tokens docs<br/>1024 tokens code]
        CH --> EMB[Embedder<br/>BGE-M3 1024-dim]
        EMB --> VDB[(Vector Store<br/>ChromaDB local<br/>CF Vectorize hosted)]
    end

    subgraph "Layer 3: Retrieval Engine"
        Q[User Query] --> HYB{Hybrid Search}
        HYB --> VS[Vector Search<br/>cosine similarity]
        HYB --> BM[BM25<br/>keyword matching]
        VS --> RRF[RRF Fusion]
        BM --> RRF
        RRF --> RR[Cross-Encoder<br/>Reranker + MMR]
        VDB --> VS
        VDB --> BM
    end

    subgraph "Layer 4: Generation Engine — MCP Tools (5 Milestones, 24 tools)"
        RR --> M1[M1: WASM Contracts x6<br/>Rust via xrpl-wasm-stdlib<br/>generate, ask, test, validate, context, workflow]
        RR --> M2[M2: EVM Sidechain x5<br/>Solidity on XRPL EVM<br/>generate, ask, context, test, deploy guide]
        RR --> M3[M3: Native XRPL x4<br/>DEX, AMM, NFT, Escrow<br/>via xrpl.js / xrpl-py + Hooks]
        RR --> M4[M4: Cross-Chain x3<br/>Axelar bridge, IBC, Wormhole<br/>bridge code, IBC code, ask]
        RR --> M5[M5: Full dApp Builder x5<br/>backend + frontend + indexer<br/>+ hooks orchestrator + dApp orchestrator]
        M1 & M2 & M3 & M4 & M5 --> LLM[LLM Generation<br/>GPT-oss-120b via OpenRouter<br/>with fallback model]
        TPL[Template Library<br/>WASM / Solidity / xrpl.js<br/>Hooks / NestJS / Next.js<br/>Axelar / IBC] --> LLM
    end

    subgraph "Layer 5: Distribution"
        LLM --> MCP_LOCAL[Local MCP Server<br/>stdio for Cursor / VS Code / Claude Desktop]
        LLM --> MCP_HOSTED[Hosted MCP<br/>xrplbuilder.app<br/>Cloudflare Workers]
        MCP_HOSTED --> CF_D1[D1 Database<br/>Users, API keys, usage]
        MCP_HOSTED --> CF_VEC[Vectorize<br/>BGE-M3 1024-dim index]
        MCP_HOSTED --> CF_AI[Workers AI<br/>BGE-M3 + Reranker]
        MCP_HOSTED --> CF_KV[KV<br/>Source registry + cache]
        MCP_HOSTED --> CF_Q[Queues<br/>Async ingestion]
        MCP_HOSTED --> AUTH[Auth Layer<br/>Email OTP → JWT]
    end
```

### Layer-by-Layer Summary

**Layer 1 — Data Collection:**
- `sources.json` is the single source of truth — every doc URL, GitHub repo, SDK version, and category
- Web scraper (`crawl4ai`) crawls xrpl.org, docs.xrplevm.org, hooks.xrpl.org, xrpl-hooks.readme.io
- GitHub scraper clones repos from XRPLF, ripple, XRPL-Labs, xrplevm, and community orgs
- 50+ curated sources across 5 milestones
- Hosted version has a cron job every 6 hours for auto-ingestion

**Layer 2 — Processing Pipeline:**
- `cleaner.py` → normalizes text, strips noise
- `chunker.py` → splits into token-limited chunks (512 for docs, 1024 for code)
- `embedder.py` → generates 1024-dim vectors using BGE-M3
- Stored in ChromaDB (local) or Cloudflare Vectorize (hosted)
- Version-aware metadata: each chunk tagged with SDK version, content type, paradigm (WASM/EVM/Hooks/Native)

**Layer 3 — Retrieval Engine:**
- Hybrid search: Vector search (cosine similarity) + BM25 (keyword matching)
- RRF Fusion (Reciprocal Rank Fusion) merges both result sets
- Cross-encoder reranking (NVIDIA reranker or LLM-based scoring)
- MMR (Maximal Marginal Relevance) for diversity
- Hosted version adds CF Workers AI BGE Reranker for sub-100ms edge reranking

**Layer 4 — Generation Engine (24 MCP tools across 5 milestones):**
- Each tool: accept prompt → retrieve RAG context → select template → inject into LLM prompt → generate code
- Production-grade resilience: 3 retries primary model → 2 retries fallback → max_tokens escalation on truncation
- Template library provides verified, working code patterns for each paradigm

**Layer 5 — Distribution:**
- Self-hosted: `python -m src.mcp.server` → stdio MCP → Cursor/VS Code/Claude Desktop
- Hosted SaaS: `xrplbuilder.app` on Cloudflare Workers (Next.js 15 + OpenNext + D1 + Vectorize + Workers AI + KV + Queues)

---

## Milestone Mapping

### ARBuilder → XRPLBuilder

| ARBuilder Milestone | ARBuilder Focus | XRPLBuilder Milestone | XRPLBuilder Focus | Analog |
|---------------------|-----------------|----------------------|-------------------|--------|
| M1: Stylus (6 tools) | Rust/WASM smart contracts on Arbitrum | M1: WASM Contracts (6 tools) | Rust/WASM smart contracts via `xrpl-wasm-stdlib` (XLS-0101/0102) | Direct — both are Rust → WASM |
| M2: Arbitrum SDK (3 tools) | Cross-chain bridging (L1↔L2↔L3) | M2: EVM Sidechain (5 tools) | Solidity smart contracts on XRPL EVM (Cosmos SDK chain) | EVM smart contracts |
| M3: Full dApp Builder (5 tools) | Backend + frontend + indexer + oracle | M3: Native XRPL (4 tools) | DEX, AMM, NFTokens, escrow, payment channels, Hooks via xrpl.js/xrpl-py | Native ledger features |
| M4: Orbit (5 tools) | L3 chain deployment | M4: Cross-Chain (3 tools) | Axelar bridge, IBC transfers, Wormhole integration | Cross-chain infrastructure |
| — | — | M5: Full dApp Orchestrator (5 tools) | Combines M1-M4 into full-stack dApp scaffolding | New — combines all paradigms |

### Tool Count Summary

| Milestone | Tools | Resources | Templates |
|-----------|-------|-----------|-----------|
| M1: WASM Contracts | 6 | 3 | 4 |
| M2: EVM Sidechain | 5 | 3 | 3 |
| M3: Native XRPL | 4 | 3 | 5+ |
| M4: Cross-Chain | 3 | 2 | 3 |
| M5: Full dApp | 5 | 4 | 4+ |
| **Total** | **23** | **15** | **19+** |

---

## Task Breakdown

---

### Task 1: Project Scaffolding & Data Source Registry

**Objective:** Fork ARBuilder's project structure, rebrand to XRPLBuilder, and create the XRPL-specific `sources.json` with all data sources.

**Implementation Guidance:**

1. Copy ARBuilder's directory structure:
   ```
   XRPLBuilder/
   ├── sources.json          # XRPL source registry (single source of truth)
   ├── scraper/              # Data collection module
   │   ├── config.py         # Thin wrapper around sources.json
   │   ├── scraper.py        # Web scraping with crawl4ai
   │   ├── github_scraper.py # GitHub repository cloning
   │   └── run.py            # Pipeline entry point
   ├── src/
   │   ├── preprocessing/    # Text cleaning and chunking
   │   ├── embeddings/       # Embedding and vector storage
   │   ├── templates/        # Code generation templates (WASM, EVM, Native, Hooks, Bridge)
   │   ├── utils/            # Shared utilities
   │   ├── mcp/              # MCP server for IDE integration
   │   │   ├── server.py     # MCP server (tools, resources, prompts)
   │   │   ├── tools/        # 23 MCP tool implementations
   │   │   ├── resources/    # 15 static knowledge resources
   │   │   └── prompts/      # Workflow templates
   │   └── rag/              # RAG pipeline
   ├── apps/web/             # Hosted service (Cloudflare Workers + Next.js)
   ├── tests/                # Test suites
   ├── docs/                 # Documentation
   ├── scripts/              # Utility scripts
   ├── data/                 # Raw + processed data
   ├── container/            # Docker container for code validation
   ├── environment.yml       # Conda environment
   ├── pyproject.toml        # Project metadata
   └── .env                  # Environment variables
   ```

2. Rename all references from ARBuilder/Arbitrum/Stylus to XRPLBuilder/XRPL throughout the codebase.

3. Create `sources.json` with XRPL sources organized by milestone:
   ```json
   {
     "version": 1,
     "description": "Single source of truth for all XRPLBuilder RAG data sources.",
     "sdkConfig": {
       "wasmStdlibVersion": "latest",
       "xrplJsVersion": "latest",
       "solidityVersion": "0.8.24",
       "minHooksVersion": "v3"
     },
     "sources": [
       {
         "url": "https://xls.xrpl.org/xls/XLS-0101-smart-contracts.html",
         "type": "documentation",
         "milestone": "m1",
         "category": "wasm",
         "subcategory": "official"
       },
       {
         "url": "https://github.com/ripple/xrpl-wasm-stdlib",
         "type": "github",
         "milestone": "m1",
         "category": "wasm",
         "subcategory": "official"
       }
     ]
   }
   ```
   Populate with all 50+ sources from the Background section above.

4. Update `pyproject.toml`:
   ```toml
   [project]
   name = "xrplbuilder"
   description = "AI-powered development assistant for the XRPL ecosystem"
   keywords = ["xrpl", "ripple", "xrp", "wasm", "smart-contracts", "rag", "ai"]
   ```

5. Update `environment.yml` with XRPLBuilder name and any XRPL-specific dependencies.

**Test Requirements:**
- Validate `sources.json` schema (all required fields present)
- Verify all source URLs are reachable (HTTP 200)
- Verify `python -m scraper.run --dry-run` lists all sources without errors

**Demo:**
Project scaffolded with correct directory structure. `sources.json` populated with 50+ XRPL sources across all milestones. `python -m scraper.run --dry-run` lists all sources grouped by milestone.

---

### Task 2: Data Pipeline — Scraper + Processor + Embedder

**Objective:** Adapt the scraping and processing pipeline to handle XRPL documentation formats and generate the vector database.

**Implementation Guidance:**

1. **Adapt `scraper/config.py`:**
   - Read from new `sources.json` (same format, different sources)
   - Add XRPL-specific category constants: `wasm`, `evm`, `native`, `hooks`, `bridge`, `community`

2. **Adapt `scraper/scraper.py`:**
   - xrpl.org uses a different HTML structure than docs.arbitrum.io — add custom extraction rules
   - docs.xrplevm.org uses VitePress — handle its HTML structure
   - hooks.xrpl.org is a simple landing page — scrape linked readme.io docs
   - xrpl-hooks.readme.io uses ReadMe.io platform — handle its HTML structure
   - Ensure code blocks are correctly extracted for: Rust (WASM), C (Hooks), Solidity (EVM), TypeScript (xrpl.js), Python (xrpl-py)

3. **Adapt `scraper/github_scraper.py`:**
   - Add support for XRPLF org (xrpl.js, xrpl-py, xrpl-dev-portal)
   - Add support for ripple org (xrpl-wasm-stdlib)
   - Add support for XRPL-Labs org (xrpld-hooks)
   - Add support for xrplevm org (node, contracts)
   - Add version extraction for: `xrpl-wasm-stdlib` Cargo.toml, `xrpl.js` package.json, Solidity pragma

4. **Adapt `src/preprocessing/processor.py`:**
   - Add content type detection for:
     - Rust (`.rs` files from xrpl-wasm-stdlib)
     - C (`.c` files from Hooks)
     - Solidity (`.sol` files from EVM)
     - TypeScript (`.ts` files from xrpl.js)
     - Python (`.py` files from xrpl-py)
   - Add paradigm tagging: `wasm`, `evm`, `hooks`, `native`
   - Apply 3-layer filtering (same as ARBuilder): remove vendored deps, auto-generated files, lock files

5. **Adapt `src/preprocessing/chunker.py`:**
   - 512 tokens for documentation chunks
   - 1024 tokens for code chunks
   - Handle C Hooks (typically small files, ~100 lines)
   - Handle Rust WASM contracts (similar to Stylus)

6. **Adapt `src/embeddings/vectordb.py`:**
   - Same ChromaDB + BGE-M3 1024-dim setup
   - Add metadata fields: `paradigm` (wasm/evm/hooks/native), `sdk_version`, `language` (rust/c/solidity/typescript/python)
   - Version-aware boosting in hybrid search

7. **Run full pipeline:**
   ```bash
   python -m scraper.run                    # Scrape all sources
   python -m src.preprocessing.processor    # Process into chunks
   python -m src.embeddings.vectordb        # Generate vector database
   ```

**Test Requirements:**
- Verify chunk counts per milestone (M1-M4 + Hooks)
- Verify embedding dimensions (1024)
- Verify content type distribution: Rust, C, Solidity, TypeScript, Python, documentation
- Verify hybrid search returns relevant results for test queries:
  - "how to create a WASM contract on XRPL" → M1 chunks
  - "deploy Solidity contract on XRPL EVM" → M2 chunks
  - "create AMM pool xrpl.js" → M3 chunks
  - "bridge XRP to EVM sidechain Axelar" → M4 chunks

**Demo:**
`python -m scraper.run` scrapes all 50+ sources. `python -m src.preprocessing.processor` produces chunks with correct paradigm tags. `python -m src.embeddings.vectordb` creates searchable vector DB. Query "how to create an AMM on XRPL" returns relevant xrpl.org tutorial chunks with high relevance scores.

---

### Task 3: Template Library — XRPL WASM Contracts (M1)

**Objective:** Create Rust/WASM smart contract templates using `xrpl-wasm-stdlib` patterns, analogous to ARBuilder's Stylus templates.

**Implementation Guidance:**

1. **Create `src/templates/wasm_templates.py`** with the following templates:

   **COUNTER_TEMPLATE:**
   - Basic contract with state storage and ContractCall handling
   - Demonstrates: ContractData read/write, function dispatch, event emission
   - `Cargo.toml` with `xrpl-wasm-stdlib` dependency
   - `src/lib.rs` with init function + increment/decrement/get functions

   **TOKEN_TEMPLATE:**
   - Fungible token contract using XRPL native primitives
   - Demonstrates: balance tracking, transfer logic, allowance pattern
   - Interacts with XRPL native token features where possible

   **ESCROW_TEMPLATE:**
   - Programmable escrow contract
   - Demonstrates: time-locked releases, conditional execution, multi-party escrow
   - Uses ContractData for escrow state, submits XRPL transactions for releases

   **DEX_INTEGRATION_TEMPLATE:**
   - Contract that interacts with XRPL native DEX
   - Demonstrates: placing offers, checking order book, automated market making
   - Submits OfferCreate/OfferCancel transactions from contract code

2. **Template structure** (each template is a Python dataclass):
   ```python
   @dataclass
   class WasmTemplate:
       name: str
       description: str
       contract_type: str  # "utility", "defi", "token", "nft"
       files: dict[str, str]  # filename -> content
       cargo_toml: str
       lib_rs: str
       abi_definition: str
       keywords: list[str]
   ```

3. **Create `select_wasm_template(prompt: str) -> WasmTemplate`** function:
   - Keyword matching against template keywords
   - Falls back to COUNTER_TEMPLATE for generic requests
   - Same pattern as ARBuilder's `select_stylus_template()`

4. **Follow XLS-0101 patterns:**
   - ContractCreate with `init` function for setup
   - ContractCall dispatch to named functions with typed parameters
   - ContractData for persistent storage
   - Event emission via `eventEmitted` subscription
   - ABI definition (on-chain, human-readable)

**Test Requirements:**
- Validate each template renders without errors
- Verify `Cargo.toml` has correct `xrpl-wasm-stdlib` dependency
- Verify `select_wasm_template("counter")` returns COUNTER_TEMPLATE
- Verify `select_wasm_template("token")` returns TOKEN_TEMPLATE
- Verify `select_wasm_template("escrow")` returns ESCROW_TEMPLATE
- Verify `select_wasm_template("dex")` returns DEX_INTEGRATION_TEMPLATE
- Verify unknown prompts fall back to COUNTER_TEMPLATE

**Demo:**
`select_wasm_template("counter")` returns a complete, well-structured Rust WASM contract project with `Cargo.toml`, `src/lib.rs`, and ABI definition. All templates follow XLS-0101 patterns and use `xrpl-wasm-stdlib` correctly.

---

### Task 4: Template Library — EVM Sidechain (M2) + Native XRPL (M3)

**Objective:** Create Solidity templates for XRPL EVM Sidechain and TypeScript/Python templates for native XRPL features.

**Implementation Guidance:**

1. **Create `src/templates/evm_templates.py`** with the following templates:

   **ERC20_TEMPLATE:**
   - Standard ERC20 token on XRPL EVM
   - Solidity ≤0.8.24 (Paris fork, current mainnet)
   - Hardhat config with XRPL EVM RPC endpoints:
     - Mainnet: `https://rpc.xrplevm.org` (Chain ID: 1440002)
     - Testnet: `https://rpc.testnet.xrplevm.org` (Chain ID: 1440001)
   - XRP as native gas token
   - Includes: `hardhat.config.ts`, `contracts/MyToken.sol`, `scripts/deploy.ts`, `test/MyToken.test.ts`

   **DEFI_TEMPLATE:**
   - DeFi protocol (lending pool or AMM) on XRPL EVM
   - Demonstrates: liquidity provision, swap logic, fee collection
   - Integrates with existing XRPL EVM DeFi primitives

   **NFT_TEMPLATE:**
   - ERC721 NFT collection on XRPL EVM
   - Includes: minting, metadata, marketplace listing
   - Hardhat + Foundry dual config

   Each template includes:
   - `hardhat.config.ts` pointing to XRPL EVM RPC
   - Network config for both mainnet and testnet
   - MetaMask connection instructions
   - XRP gas estimation notes

2. **Create `src/templates/native_templates.py`** with the following templates:

   **AMM_TEMPLATE:**
   - Create and manage AMM pools via xrpl.js
   - TypeScript implementation using `xrpl` package
   - Demonstrates: `AMMCreate`, `AMMDeposit`, `AMMWithdraw`, `AMMVote`, `AMMBid`
   - Includes Python alternative using `xrpl-py`

   **DEX_TEMPLATE:**
   - Place and manage offers on XRPL native DEX
   - Demonstrates: `OfferCreate`, `OfferCancel`, order book queries
   - Includes: limit orders, market orders, cross-currency payments

   **NFTOKEN_TEMPLATE:**
   - Mint and trade NFTokens on XRPL
   - Demonstrates: `NFTokenMint`, `NFTokenCreateOffer`, `NFTokenAcceptOffer`, `NFTokenBurn`
   - Includes: metadata handling, transfer fees, collection management

   **ESCROW_TEMPLATE:**
   - Time-locked and conditional escrows
   - Demonstrates: `EscrowCreate`, `EscrowFinish`, `EscrowCancel`
   - Includes: crypto-conditions, time-based releases, fungible token escrows (MPTs)

   **PAYMENT_CHANNEL_TEMPLATE:**
   - Payment channel setup and claims
   - Demonstrates: `PaymentChannelCreate`, `PaymentChannelClaim`, `PaymentChannelFund`
   - Includes: off-chain payment signing, channel expiration

   Each native template includes:
   - TypeScript version (xrpl.js) as primary
   - Python version (xrpl-py) as alternative
   - Network config (mainnet, testnet, devnet)
   - Wallet setup instructions (seed-based, Xumm, GemWallet)

3. **Create `src/templates/hooks_templates.py`** with:

   **BASIC_HOOK_TEMPLATE:**
   - Simple Hook that logs transaction details
   - C implementation with `hook()` and `cbak()` functions
   - Demonstrates: state read/write, transaction inspection

   **FILTER_HOOK_TEMPLATE:**
   - Hook that filters transactions based on conditions
   - Demonstrates: amount thresholds, destination filtering, time-based rules

4. **Create template selection functions:**
   ```python
   select_evm_template(prompt: str) -> EvmTemplate
   select_native_template(prompt: str) -> NativeTemplate
   select_hooks_template(prompt: str) -> HooksTemplate
   ```

**Test Requirements:**
- Validate Solidity templates have correct pragma version (≤0.8.24)
- Validate Hardhat configs have correct XRPL EVM chain IDs and RPC URLs
- Validate xrpl.js templates use correct transaction types (`AMMCreate`, `OfferCreate`, etc.)
- Validate xrpl-py templates use correct models
- Validate Hooks templates have `hook()` and `cbak()` functions
- Verify template selection returns correct template for each prompt type

**Demo:**
Templates render with correct XRPL EVM chain IDs (1440002 mainnet, 1440001 testnet), RPC URLs, and xrpl.js transaction structures. `select_native_template("create AMM pool")` returns AMM_TEMPLATE with working xrpl.js code.

---

### Task 5: Template Library — Cross-Chain (M4) + Full dApp (M5)

**Objective:** Create cross-chain bridging templates and full-stack dApp templates.

**Implementation Guidance:**

1. **Create `src/templates/bridge_templates.py`** with:

   **AXELAR_BRIDGE_TEMPLATE:**
   - Bridge XRP from XRPL mainnet to EVM Sidechain via Axelar
   - TypeScript implementation
   - Demonstrates: Axelar SDK usage, XRP deposit to bridge contract, confirmation tracking
   - Includes: bridge status monitoring, error handling, retry logic

   **AXELAR_GMP_TEMPLATE:**
   - Cross-chain contract calls via Axelar General Message Passing
   - Solidity contract on XRPL EVM that receives GMP messages
   - TypeScript script to send GMP messages from XRPL
   - Demonstrates: `callContract()`, `callContractWithToken()`, message encoding/decoding

   **IBC_TRANSFER_TEMPLATE:**
   - IBC transfers from XRPL EVM to Cosmos chains
   - Demonstrates: IBC channel setup, token transfer, acknowledgment handling
   - Includes: transfers to Osmosis, Cosmos Hub, Noble

2. **Adapt `src/templates/frontend_templates.py`** with XRPL-specific frontends:

   **NEXTJS_XRPL_TEMPLATE:**
   - Next.js 14 + xrpl.js + wallet integration
   - Wallet options: Xumm (mobile), GemWallet (browser extension), Crossmark
   - Demonstrates: wallet connection, transaction signing, balance display, DEX interaction
   - DaisyUI for component styling

   **NEXTJS_EVM_TEMPLATE:**
   - Next.js 14 + wagmi v2 + RainbowKit v2 for XRPL EVM Sidechain
   - MetaMask + Keplr wallet support
   - XRPL EVM network config pre-configured
   - Demonstrates: contract interaction, token transfers, bridge UI

3. **Adapt `src/templates/backend_templates.py`** with XRPL-specific backends:

   **NESTJS_XRPL_TEMPLATE:**
   - NestJS backend with xrpl.js integration
   - Demonstrates: XRPL client connection, transaction submission, webhook handling
   - Includes: health checks, rate limiting, error handling

   **EXPRESS_XRPL_TEMPLATE:**
   - Express backend with xrpl.js (lightweight alternative)
   - Demonstrates: REST API for XRPL operations, WebSocket subscriptions

4. **Adapt `src/templates/indexer_templates.py`** for XRPL EVM:

   **EVM_SUBGRAPH_TEMPLATE:**
   - The Graph subgraph for XRPL EVM contracts
   - Demonstrates: event indexing, entity mapping, GraphQL queries
   - Pre-configured for XRPL EVM network

5. **Create template selection functions:**
   ```python
   select_bridge_template(prompt: str) -> BridgeTemplate
   select_frontend_template(prompt: str) -> FrontendTemplate
   select_backend_template(prompt: str) -> BackendTemplate
   select_indexer_template(prompt: str) -> IndexerTemplate
   ```

**Test Requirements:**
- Validate Axelar bridge templates have correct contract addresses
- Validate IBC templates have correct channel IDs
- Validate frontend templates connect to correct XRPL networks
- Validate backend templates use correct xrpl.js client configuration
- Verify all template selection functions return correct templates

**Demo:**
Full template library renders all cross-chain and dApp templates with correct XRPL network configs. `select_bridge_template("bridge XRP to EVM")` returns AXELAR_BRIDGE_TEMPLATE. `select_frontend_template("XRPL native app")` returns NEXTJS_XRPL_TEMPLATE.

---

### Task 6: MCP Tools — M1 WASM Contract Tools (6 tools)

**Objective:** Implement the core MCP tools for XRPL WASM smart contract development (Rust via `xrpl-wasm-stdlib`).

**Implementation Guidance:**

Create 6 tools in `src/mcp/tools/`, each inheriting from `BaseTool`:

1. **`get_wasm_context.py` — `GetWasmContextTool`**
   - RAG retrieval for WASM contract docs and code examples
   - Input: `query` (string), `n_results` (int, default 5), `content_type` (all/docs/code), `rerank` (bool, default true)
   - Searches ChromaDB/Vectorize with paradigm filter `wasm`
   - Returns: relevant documentation chunks and code examples from xrpl-wasm-stdlib, XLS-0101, XLS-0102

2. **`generate_wasm_code.py` — `GenerateWasmCodeTool`**
   - Generate Rust WASM contracts from natural language prompts
   - Input: `prompt` (string), `contract_type` (string, optional), `target_version` (string, optional)
   - Pipeline: select template → retrieve RAG context → inject into LLM prompt → generate code → post-process
   - Uses `select_wasm_template()` for template selection
   - Post-processing: ensure correct `Cargo.toml` dependencies, `xrpl-wasm-stdlib` imports, ABI definition
   - Output: complete project files (Cargo.toml, src/lib.rs, ABI)

3. **`ask_wasm.py` — `AskWasmTool`**
   - Q&A about WASM contract development, debugging, concept explanations
   - Input: `question` (string)
   - Pipeline: retrieve RAG context for question → inject into LLM prompt → generate answer
   - Handles: "How do I store data?", "What is ContractCall?", "How do I emit events?", debugging errors

4. **`generate_tests.py` — `GenerateWasmTestsTool`**
   - Generate unit/integration tests for WASM contracts
   - Input: `contract_code` (string), `test_type` (unit/integration/all)
   - Generates Rust test modules using `#[cfg(test)]`
   - Includes: edge cases, error conditions, state verification

5. **`get_workflow.py` — `GetWasmWorkflowTool`**
   - Build/deploy/test workflow guidance for WASM contracts
   - Input: `workflow_type` (build/deploy/test), `network` (mainnet/testnet/devnet)
   - Returns: step-by-step commands for:
     - Build: `cargo build --target wasm32-unknown-unknown --release`
     - Deploy: ContractCreate transaction via xrpl.js/xrpl-py
     - Test: `cargo test` + integration test setup

6. **`validate_wasm_code.py` — `ValidateWasmCodeTool`**
   - Compile-check WASM contracts
   - Input: `code` (string), `cargo_toml` (string, optional)
   - Runs `cargo build --target wasm32-unknown-unknown` via Docker
   - Up to 3 auto-fix attempts with XRPL-specific error guidance
   - Returns: compilation result + fix suggestions

Create supporting resources:

7. **`src/mcp/resources/wasm_rules.py`** — Coding guidelines for xrpl-wasm-stdlib:
   - Required project structure (Cargo.toml, src/lib.rs)
   - xrpl-wasm-stdlib API patterns
   - ContractData storage patterns
   - Event emission patterns
   - ABI definition format
   - Common pitfalls and constraints

8. **`src/mcp/resources/xrpl_networks.py`** — XRPL network endpoints:
   ```python
   XRPL_NETWORKS = {
       "mainnet": {"rpc": "wss://xrplcluster.com", "chain_id": None},
       "testnet": {"rpc": "wss://s.altnet.rippletest.net:51233", "chain_id": None},
       "devnet": {"rpc": "wss://s.devnet.rippletest.net:51233", "chain_id": None},
       "evm_mainnet": {"rpc": "https://rpc.xrplevm.org", "chain_id": 1440002},
       "evm_testnet": {"rpc": "https://rpc.testnet.xrplevm.org", "chain_id": 1440001},
       "hooks_testnet": {"rpc": "wss://hooks-testnet-v3.xrpl-labs.com", "chain_id": None},
   }
   ```

**Test Requirements:**
- Unit tests for each tool with mocked LLM responses
- Verify RAG context is injected correctly into LLM prompts
- Verify `generate_wasm_code(prompt="Create a counter")` returns valid Rust code with correct imports
- Verify `ask_wasm(question="How do I store data?")` returns answer referencing ContractData
- Verify `get_workflow(workflow_type="deploy", network="testnet")` returns correct commands
- Verify `validate_wasm_code(code="...")` returns compilation result

**Demo:**
`generate_wasm_code(prompt="Create a counter contract")` returns compilable Rust code with `xrpl-wasm-stdlib` imports, correct `Cargo.toml`, and ABI definition. `ask_wasm(question="How do I store data in a WASM contract?")` returns RAG-backed answer referencing XLS-0101 ContractData patterns.

---

### Task 7: MCP Tools — M2 EVM + M3 Native + M4 Cross-Chain Tools

**Objective:** Implement remaining MCP tools for EVM Sidechain, native XRPL features, and cross-chain bridging.

**Implementation Guidance:**

**M2: EVM Sidechain Tools (5 tools):**

1. **`generate_evm_code.py` — `GenerateEvmCodeTool`**
   - Solidity contract generation for XRPL EVM Sidechain
   - Input: `prompt` (string), `contract_type` (erc20/defi/nft), `solidity_version` (default "0.8.24")
   - Uses `select_evm_template()` + RAG context from docs.xrplevm.org
   - Output: Solidity contract + Hardhat config with XRPL EVM network

2. **`ask_evm.py` — `AskEvmTool`**
   - Q&A about XRPL EVM development
   - Input: `question` (string)
   - Handles: "How do I deploy to XRPL EVM?", "What Solidity version?", "How to use MetaMask with XRPL EVM?"

3. **`get_evm_context.py` — `GetEvmContextTool`**
   - RAG retrieval for EVM sidechain docs
   - Input: `query` (string), `n_results` (int), `content_type` (all/docs/code)
   - Filters by paradigm `evm`

4. **`generate_evm_tests.py` — `GenerateEvmTestsTool`**
   - Hardhat/Foundry test generation for XRPL EVM contracts
   - Input: `contract_code` (string), `framework` (hardhat/foundry)
   - Output: test files with XRPL EVM network fork config

5. **`deploy_evm_guide.py` — `DeployEvmGuideTool`**
   - Deployment workflow guidance (Remix/Hardhat/Foundry to XRPL EVM)
   - Input: `framework` (remix/hardhat/foundry), `network` (mainnet/testnet)
   - Returns: step-by-step deployment commands with correct RPC URLs and chain IDs

**M3: Native XRPL Tools (4 tools):**

6. **`generate_native_code.py` — `GenerateNativeCodeTool`**
   - Generate xrpl.js/xrpl-py code for native XRPL features
   - Input: `prompt` (string), `feature` (amm/dex/nft/escrow/payment_channel), `language` (typescript/python)
   - Uses `select_native_template()` + RAG context from xrpl.org tutorials
   - Output: TypeScript (xrpl.js) or Python (xrpl-py) code

7. **`ask_native.py` — `AskNativeTool`**
   - Q&A about native XRPL features
   - Input: `question` (string)
   - Handles: "How do I create an AMM?", "What is an NFToken?", "How do payment channels work?"

8. **`get_native_context.py` — `GetNativeContextTool`**
   - RAG retrieval for xrpl.org docs and xrpl.js/xrpl-py code
   - Input: `query` (string), `n_results` (int), `content_type` (all/docs/code)
   - Filters by paradigm `native`

9. **`generate_hooks_code.py` — `GenerateHooksCodeTool`**
   - Generate C/WASM Hooks code for Xahau
   - Input: `prompt` (string), `hook_type` (basic/filter/custom)
   - Uses `select_hooks_template()` + RAG context from hooks.xrpl.org
   - Output: C source code with `hook()` and `cbak()` functions
   - Includes: compilation instructions for Hooks Builder

**M4: Cross-Chain Tools (3 tools):**

10. **`generate_bridge_code.py` — `GenerateBridgeCodeTool`**
    - Axelar bridge code generation (XRPL ↔ EVM Sidechain)
    - Input: `bridge_type` (xrp_to_evm/evm_to_xrpl/gmp), `amount` (string, optional)
    - Uses `select_bridge_template()` + RAG context from Axelar docs
    - Output: TypeScript bridge script with Axelar SDK

11. **`generate_ibc_code.py` — `GenerateIbcCodeTool`**
    - IBC transfer code generation (XRPL EVM ↔ Cosmos chains)
    - Input: `destination_chain` (osmosis/cosmos_hub/noble), `token` (string)
    - Output: TypeScript IBC transfer script

12. **`ask_bridging.py` — `AskBridgingTool`**
    - Cross-chain Q&A
    - Input: `question` (string)
    - Handles: "How do I bridge XRP to EVM?", "What is Axelar GMP?", "How does IBC work with XRPL EVM?"

Create supporting resources for each milestone:

13. **`src/mcp/resources/evm_rules.py`** — XRPL EVM coding guidelines (Solidity version, gas considerations, MetaMask config)
14. **`src/mcp/resources/native_rules.py`** — Native XRPL coding guidelines (xrpl.js patterns, transaction types, wallet setup)
15. **`src/mcp/resources/hooks_rules.py`** — Hooks coding guidelines (C patterns, hook()/cbak(), state management, computational limits)
16. **`src/mcp/resources/bridge_rules.py`** — Cross-chain guidelines (Axelar patterns, IBC channels, Wormhole integration)

**Test Requirements:**
- Unit tests for each of the 12 tools with mocked LLM responses
- Verify correct network configs in generated code (chain IDs, RPC URLs)
- Verify correct SDK versions (Solidity ≤0.8.24, xrpl.js latest)
- Verify `generate_native_code(prompt="Create an AMM pool")` returns working xrpl.js code with `AMMCreate` transaction
- Verify `generate_bridge_code(bridge_type="xrp_to_evm")` returns Axelar bridge script
- Verify `generate_hooks_code(prompt="Filter payments over 100 XRP")` returns C code with `hook()` function

**Demo:**
All 12 tools functional. `generate_native_code(prompt="Create an AMM pool", language="typescript")` returns working xrpl.js code. `generate_evm_code(prompt="ERC20 token")` returns Solidity contract with XRPL EVM Hardhat config. `generate_bridge_code(bridge_type="xrp_to_evm")` returns Axelar integration code.

---

### Task 8: MCP Tools — M5 Full dApp Orchestrator

**Objective:** Implement the orchestrator tool that coordinates all other tools to scaffold complete dApps.

**Implementation Guidance:**

1. **Create `src/mcp/tools/orchestrate_dapp.py` — `OrchestrateDappTool`:**
   - Input:
     ```json
     {
       "prompt": "Build a token swap dApp on XRPL",
       "components": ["wasm_contract", "backend", "frontend", "indexer", "bridge"],
       "contract_paradigm": "wasm|evm|hooks|native",
       "backend_framework": "nestjs|express",
       "frontend_wallet": "xumm|metamask|both"
     }
     ```
   - Orchestration pipeline:
     1. Generate contract (WASM/EVM/Hooks based on `contract_paradigm`)
     2. Extract ABI from generated contract
     3. Generate backend with ABI injection (`__ABI_PLACEHOLDER__` replacement)
     4. Generate frontend with ABI injection and wallet config
     5. Generate indexer (if EVM contract → The Graph subgraph)
     6. Generate bridge code (if cross-chain components requested)
     7. Generate `setup.sh`, `deploy.sh`, `start.sh` scripts
   - Output: complete monorepo structure:
     ```
     my-xrpl-dapp/
     ├── contracts/          # WASM (Rust) or EVM (Solidity) or Hooks (C)
     ├── backend/            # NestJS or Express with xrpl.js
     ├── frontend/           # Next.js with xrpl.js or wagmi
     ├── indexer/            # The Graph subgraph (EVM only)
     ├── bridge/             # Axelar bridge scripts (if cross-chain)
     ├── setup.sh            # One-command project setup
     ├── deploy.sh           # One-command deployment
     ├── start.sh            # One-command start all services
     ├── .env.example        # Environment variables template
     └── README.md           # Project documentation
     ```

2. **Create `src/mcp/tools/orchestrate_hooks.py` — `OrchestrateHooksTool`:**
   - Specialized orchestrator for Hooks-based applications
   - Input: `prompt` (string), `hook_type` (basic/filter/custom), `include_frontend` (bool)
   - Generates: Hook C code + deployment script + optional frontend

3. **Create `src/mcp/tools/generate_backend.py` — `GenerateBackendTool`:**
   - NestJS/Express backend with xrpl.js integration
   - Input: `prompt` (string), `framework` (nestjs/express), `contract_abi` (string, optional)
   - ABI injection for contract interaction endpoints

4. **Create `src/mcp/tools/generate_frontend.py` — `GenerateFrontendTool`:**
   - Next.js frontend with wallet integration
   - Input: `prompt` (string), `wallet_type` (xumm/metamask/both), `contract_abi` (string, optional)
   - Two modes:
     - Native XRPL: xrpl.js + Xumm/GemWallet
     - EVM Sidechain: wagmi + RainbowKit + MetaMask/Keplr

5. **Create `src/mcp/tools/generate_indexer.py` — `GenerateIndexerTool`:**
   - The Graph subgraph for XRPL EVM contracts
   - Input: `prompt` (string), `contract_abi` (string), `events` (list of event names)
   - Output: subgraph.yaml, schema.graphql, mapping.ts

6. **Adapt `src/utils/abi_extractor.py`:**
   - Support Rust WASM ABI extraction (from xrpl-wasm-stdlib contract definitions)
   - Support Solidity ABI extraction (from compiled artifacts)
   - Support Hooks ABI extraction (from C function signatures)

7. **Create `src/utils/env_config.py`:**
   - XRPL-specific environment variables:
     ```python
     XRPL_NETWORK = "testnet"
     XRPL_RPC_URL = "wss://s.altnet.rippletest.net:51233"
     XRPL_EVM_RPC_URL = "https://rpc.testnet.xrplevm.org"
     XRPL_EVM_CHAIN_ID = 1440001
     XRPL_SEED = ""  # Wallet seed (never committed)
     BACKEND_PORT = 3001
     FRONTEND_PORT = 3000
     ```

**Test Requirements:**
- End-to-end test: prompt → full dApp scaffold with all components wired together
- Verify ABI extraction works for Rust WASM and Solidity contracts
- Verify `__ABI_PLACEHOLDER__` is replaced in backend and frontend templates
- Verify `setup.sh`, `deploy.sh`, `start.sh` are generated and executable
- Verify `.env.example` contains all required XRPL environment variables
- Verify monorepo structure is correct for each contract paradigm (WASM/EVM/Hooks/Native)

**Demo:**
`orchestrate_dapp(prompt="Build a token swap dApp on XRPL", components=["wasm_contract", "backend", "frontend"])` produces a complete monorepo with Rust WASM contract, NestJS backend with xrpl.js, Next.js frontend with Xumm wallet integration, and deployment scripts. All components are wired together with correct ABI injection and environment configuration.

---

### Task 9: MCP Server + Local stdio Integration

**Objective:** Wire all tools, resources, and prompts into the MCP server for local IDE integration.

**Implementation Guidance:**

1. **Adapt `src/mcp/server.py`:**
   - Register all 23 tools:
     - M1: `GetWasmContextTool`, `GenerateWasmCodeTool`, `AskWasmTool`, `GenerateWasmTestsTool`, `GetWasmWorkflowTool`, `ValidateWasmCodeTool`
     - M2: `GenerateEvmCodeTool`, `AskEvmTool`, `GetEvmContextTool`, `GenerateEvmTestsTool`, `DeployEvmGuideTool`
     - M3: `GenerateNativeCodeTool`, `AskNativeTool`, `GetNativeContextTool`, `GenerateHooksCodeTool`
     - M4: `GenerateBridgeCodeTool`, `GenerateIbcCodeTool`, `AskBridgingTool`
     - M5: `OrchestrateDappTool`, `OrchestrateHooksTool`, `GenerateBackendTool`, `GenerateFrontendTool`, `GenerateIndexerTool`
   - Register all 15 resources:
     - M1: `xrpl://wasm/rules`, `xrpl://wasm/workflow`, `xrpl://config/networks`
     - M2: `xrpl://evm/rules`, `xrpl://evm/networks`, `xrpl://evm/deploy`
     - M3: `xrpl://native/rules`, `xrpl://native/transactions`, `xrpl://hooks/rules`
     - M4: `xrpl://bridge/axelar`, `xrpl://bridge/ibc`
     - M5: `xrpl://dapp/backend`, `xrpl://dapp/frontend`, `xrpl://dapp/indexer`, `xrpl://dapp/wallets`
   - Register workflow prompts:
     - `build-wasm-contract` — WASM contract build workflow
     - `deploy-evm-contract` — EVM contract deployment workflow
     - `create-amm` — Native XRPL AMM creation workflow
     - `bridge-xrp` — XRP bridging workflow
     - `scaffold-dapp` — Full dApp scaffolding workflow

2. **Update tool definitions with correct input schemas** for each tool.

3. **Create `src/mcp/prompts/workflows.py`:**
   - XRPL-specific workflow templates for each paradigm
   - Include network-specific commands and configurations

4. **Test stdio transport:**
   ```bash
   # Verify server starts
   python -m src.mcp.server
   # Should output: "XRPLBuilder MCP Server started"
   # "Capabilities: 23 tools, 15 resources, 5 prompts"

   # Test tool listing
   echo '{"method": "tools/list"}' | python -m src.mcp.server

   # Test tool call
   echo '{"method": "tools/call", "params": {"name": "ask_wasm", "arguments": {"question": "How do I create a WASM contract?"}}}' | python -m src.mcp.server
   ```

5. **Create IDE configuration files:**

   **Cursor** (`~/.cursor/mcp.json`):
   ```json
   {
     "mcpServers": {
       "xrplbuilder": {
         "command": "/path/to/miniconda3/envs/xrplbuilder/bin/python3",
         "args": ["-m", "src.mcp.server"],
         "env": {
           "OPENROUTER_API_KEY": "your-api-key",
           "PYTHONPATH": "/path/to/XRPLBuilder"
         }
       }
     }
   }
   ```

   **Claude Desktop** (`~/Library/Application Support/Claude/claude_desktop_config.json`):
   ```json
   {
     "mcpServers": {
       "xrplbuilder": {
         "command": "python",
         "args": ["-m", "src.mcp.server"],
         "cwd": "/path/to/XRPLBuilder",
         "env": {
           "OPENROUTER_API_KEY": "your-api-key"
         }
       }
     }
   }
   ```

6. **Create `CLAUDE.md` / `.cursorrules`** with XRPL-specific development guidelines:
   - WASM contract constraints (xrpl-wasm-stdlib API, ContractData patterns, ABI format)
   - EVM sidechain specifics (Solidity ≤0.8.24, XRPL EVM chain IDs, XRP as gas)
   - Hooks patterns (hook()/cbak(), C macros, computational limits)
   - Native XRPL patterns (xrpl.js transaction types, wallet setup, network config)
   - Cross-chain patterns (Axelar GMP, IBC channels)

**Test Requirements:**
- `echo '{"method": "tools/list"}' | python -m src.mcp.server` returns all 23 tools
- Each tool callable via JSON-RPC and returns valid response
- `echo '{"method": "resources/list"}' | python -m src.mcp.server` returns all 15 resources
- `echo '{"method": "prompts/list"}' | python -m src.mcp.server` returns all 5 prompts
- Cursor integration works: add to mcp.json, restart, verify tools appear

**Demo:**
Add XRPLBuilder to Cursor via `python -m src.mcp.server`. Ask "Generate a WASM counter contract" and get working Rust code in the IDE. Ask "How do I create an AMM on XRPL?" and get a RAG-backed answer with xrpl.js code examples.

---

### Task 10: Hosted SaaS — Cloudflare Workers Deployment

**Objective:** Deploy XRPLBuilder as a hosted service on Cloudflare, mirroring ARBuilder's arbuilder.app architecture.

**Implementation Guidance:**

1. **Adapt `apps/web/` Next.js app:**

   **Rebrand UI:**
   - Update `apps/web/src/app/layout.tsx` — XRPLBuilder branding, SEO meta, JSON-LD structured data
   - Update `apps/web/src/app/page.tsx` — Landing page with M1-M5 feature sections, XRPL ecosystem branding
   - Update `apps/web/src/app/playground/page.tsx` — Interactive tool playground for all 23 tools
   - Update `apps/web/src/app/transparency/page.tsx` — Show all ingested XRPL sources and templates
   - Update favicon, logo, Open Graph images

   **MCP Route:**
   - Update `apps/web/src/app/mcp/route.ts` — Register all 23 XRPL tools with correct input schemas
   - Import all tool implementations from `apps/web/src/lib/tools/`

   **Tool Implementations (TypeScript for Workers runtime):**
   - Create `apps/web/src/lib/tools/` with TypeScript implementations of all 23 tools:
     - `getStylusContext.ts` → `getWasmContext.ts`
     - `generateStylusCode.ts` → `generateWasmCode.ts`
     - `askStylus.ts` → `askWasm.ts`
     - `generateTests.ts` → `generateWasmTests.ts`
     - `getWorkflow.ts` → `getWasmWorkflow.ts`
     - New: `generateEvmCode.ts`, `askEvm.ts`, `getEvmContext.ts`, `generateEvmTests.ts`, `deployEvmGuide.ts`
     - New: `generateNativeCode.ts`, `askNative.ts`, `getNativeContext.ts`, `generateHooksCode.ts`
     - New: `generateBridgeCode.ts`, `generateIbcCode.ts`, `askBridging.ts`
     - New: `orchestrateDapp.ts`, `orchestrateHooks.ts`, `generateBackend.ts`, `generateFrontend.ts`, `generateIndexer.ts`

   **Vectorize:**
   - Adapt `apps/web/src/lib/vectorize.ts` — same BGE-M3 1024-dim
   - Update metadata schema: add `paradigm` (wasm/evm/hooks/native), `language` (rust/c/solidity/typescript/python)
   - Update content type mapping for XRPL sources

   **Ingestion Pipeline:**
   - Adapt `apps/web/src/lib/ingestPipeline.ts`:
     - xrpl.org HTML structure (different from docs.arbitrum.io)
     - docs.xrplevm.org VitePress structure
     - hooks.xrpl.org / xrpl-hooks.readme.io ReadMe.io structure
     - GitHub scraping for XRPLF, ripple, XRPL-Labs, xrplevm orgs
   - Adapt `apps/web/src/lib/scraper.ts` — custom HTMLRewriter rules for XRPL doc sites
   - Adapt `apps/web/src/lib/github.ts` — add org support for XRPL ecosystem
   - Adapt `apps/web/src/lib/chunker.ts` — handle Rust, C, Solidity, TypeScript, Python

   **Templates:**
   - Create `apps/web/src/lib/templates/wasmTemplates.ts` — TypeScript port of WASM templates
   - Create `apps/web/src/lib/templates/evmTemplates.ts` — TypeScript port of EVM templates
   - Create `apps/web/src/lib/templates/nativeTemplates.ts` — TypeScript port of native templates
   - Adapt `apps/web/src/lib/templates/sdkTemplates.ts` → bridge/IBC templates

2. **Configure `wrangler.jsonc`:**
   ```jsonc
   {
     "name": "xrplbuilder",
     "main": "./worker.ts",
     "compatibility_date": "2025-12-01",
     "compatibility_flags": ["nodejs_compat", "global_fetch_strictly_public"],

     // Cron trigger for periodic source ingestion (every 6 hours)
     "triggers": { "crons": ["0 */6 * * *"] },

     // D1 Database for users, API keys, and usage logs
     "d1_databases": [{
       "binding": "DB",
       "database_name": "xrplbuilder",
       "database_id": "<create-new>"
     }],

     // Vectorize for RAG embeddings (BGE-M3, 1024 dimensions)
     "vectorize": [{
       "binding": "VECTORIZE",
       "index_name": "xrplbuilder"
     }],

     // Workers AI for embeddings and reranking
     "ai": { "binding": "AI" },

     // Queue for async ingestion (large repos)
     "queues": {
       "producers": [{ "binding": "INGEST_QUEUE", "queue": "xrplbuilder-ingest" }],
       "consumers": [{ "queue": "xrplbuilder-ingest", "max_batch_size": 1, "max_retries": 3 }]
     },

     // KV for caching
     "kv_namespaces": [{
       "binding": "KV",
       "id": "<create-new>"
     }],

     // Self-reference for cron handler
     "services": [{
       "binding": "WORKER_SELF_REFERENCE",
       "service": "xrplbuilder"
     }]
   }
   ```

3. **Auth system** (same as ARBuilder):
   - Email OTP via Resend
   - JWT access tokens + refresh tokens
   - D1 tables: `users`, `api_keys`, `otp_codes`, `usage_logs`
   - API key format: `xrpl_` prefix (vs ARBuilder's `arb_`)

4. **Database migrations:**
   - `0001_initial_schema.sql` — users, api_keys tables
   - `0002_otp_codes.sql` — OTP verification
   - `0003_refresh_tokens.sql` — JWT refresh tokens

5. **Admin UI:**
   - Source management (add/remove/refresh sources)
   - Ingestion progress monitoring
   - Usage analytics dashboard

6. **Landing page sections:**
   - M1: WASM Smart Contracts (Rust)
   - M2: EVM Sidechain (Solidity)
   - M3: Native XRPL (xrpl.js)
   - M4: Cross-Chain (Axelar/IBC)
   - M5: Full dApp Builder
   - Quick start code snippets for each paradigm

**Test Requirements:**
- `wrangler dev` runs locally without errors
- MCP endpoint (`/mcp`) responds to `tools/list` and `tools/call` requests
- Ingestion pipeline processes at least one source end-to-end (scrape → chunk → embed → upsert)
- Auth flow works: sign up → OTP → JWT → API key generation
- API key authentication works on MCP endpoint
- Playground page renders all 23 tools

**Demo:**
`xrplbuilder.app` live on Cloudflare. Users can:
1. Sign up with email, verify OTP
2. Generate API key from dashboard
3. Connect via: `claude mcp add xrplbuilder -- npx -y mcp-remote https://xrplbuilder.app/mcp --header "Authorization: Bearer API_KEY"`
4. Generate XRPL code from their IDE
5. Use the playground to test tools interactively

---

### Task 11: CI/CD, Testing, and Documentation

**Objective:** Set up automated testing, deployment pipelines, and comprehensive documentation.

**Implementation Guidance:**

1. **GitHub Actions Workflows:**

   **`qa.yml`** — Triggered on PRs to main and push to main:
   ```yaml
   jobs:
     typescript:
       - cd apps/web && npx tsc --noEmit
     python-lint:
       - ruff check .
     python-tests:
       - pytest tests/ -x --timeout=120
   ```

   **`maintenance.yml`** — Weekly (Mon 6AM UTC) + manual:
   - SDK monitoring: check crates.io for xrpl-wasm-stdlib updates, npm for xrpl.js updates
   - Health check: verify all source repos are accessible (not archived/deleted)
   - Discovery: search GitHub for new XRPL community repos
   - Sync sources: push `sources.json` to CF KV registry

   **`refresh-rag.yml`** — Manual trigger:
   - Full RAG refresh: scrape all sources → process → migrate to Vectorize

   **`deploy-staging.yml`** — Manual trigger:
   - Deploy to staging environment on Cloudflare

2. **Test Suites:**

   **`tests/mcp_tools/`** — Unit tests for each of the 23 tools:
   - `test_get_wasm_context.py`
   - `test_generate_wasm_code.py`
   - `test_ask_wasm.py`
   - `test_generate_wasm_tests.py`
   - `test_get_wasm_workflow.py`
   - `test_validate_wasm_code.py`
   - `test_generate_evm_code.py`
   - `test_ask_evm.py`
   - `test_generate_native_code.py`
   - `test_generate_hooks_code.py`
   - `test_generate_bridge_code.py`
   - `test_orchestrate_dapp.py`
   - `test_m2_e2e.py` — M2 end-to-end tests
   - `test_m3_e2e.py` — M3 end-to-end tests
   - `benchmark.py` — Evaluation framework

   **`tests/test_templates.py`** — Template validation tests:
   - Verify all templates render without errors
   - Verify correct SDK versions and dependencies
   - Verify template selection logic

   **`tests/test_retrieval.py`** — RAG retrieval quality tests:
   - Verify hybrid search returns relevant results for XRPL queries
   - Verify paradigm filtering works (wasm/evm/hooks/native)
   - Verify version-aware boosting

3. **Documentation:**

   **`README.md`:**
   - Architecture diagram (mermaid)
   - Quick start (hosted + self-hosted)
   - All 23 MCP tools reference table
   - XRPL development guidelines for each paradigm
   - Data sources table
   - Setup instructions
   - Troubleshooting guide

   **`CLAUDE.md` / `.cursorrules`:**
   - XRPL WASM contract constraints (xrpl-wasm-stdlib API, XLS-0101 patterns)
   - XRPL EVM specifics (Solidity ≤0.8.24, chain IDs, XRP as gas)
   - Hooks patterns (C, hook()/cbak(), computational limits)
   - Native XRPL patterns (xrpl.js transaction types, wallet setup)
   - Network endpoints table

   **`CONTRIBUTING.md`:**
   - Development setup
   - Adding new tools
   - Adding new data sources
   - Code formatting (black, ruff)
   - Commit guidelines

   **`docs/DATA_CURATION_POLICY.md`:**
   - XRPL source curation rules
   - Minimum SDK version requirements
   - Community repo acceptance criteria
   - Version tracking policy

   **`docs/VERIFICATION_PIPELINE.md`:**
   - How sources are verified
   - Compilation testing for WASM contracts
   - Health check procedures

   **Tutorial video script** — `docs/TUTORIAL_VIDEO_SCRIPT.md`:
   - Demo: generate WASM contract → deploy to testnet
   - Demo: generate EVM contract → deploy to XRPL EVM
   - Demo: create AMM via xrpl.js
   - Demo: scaffold full dApp with orchestrator

**Test Requirements:**
- All CI checks pass on push to main
- `pytest tests/ -v` passes with >90% coverage on tool logic
- `cd apps/web && npx tsc --noEmit` passes
- `ruff check .` passes
- README provides clear onboarding path for new contributors

**Demo:**
Push to main triggers CI pipeline. All tests green. Staging auto-deploys. README provides clear documentation for:
1. New users (quick start with hosted service)
2. Self-hosted users (local setup guide)
3. Contributors (development setup + adding tools/sources)

---

## Timeline Estimate

| Task | Estimated Effort | Dependencies |
|------|-----------------|--------------|
| Task 1: Project Scaffolding | 2-3 days | None |
| Task 2: Data Pipeline | 3-5 days | Task 1 |
| Task 3: WASM Templates (M1) | 3-4 days | Task 1 |
| Task 4: EVM + Native Templates (M2/M3) | 4-5 days | Task 1 |
| Task 5: Cross-Chain + dApp Templates (M4/M5) | 3-4 days | Task 1 |
| Task 6: M1 WASM Tools | 5-7 days | Tasks 2, 3 |
| Task 7: M2/M3/M4 Tools | 7-10 days | Tasks 2, 4 |
| Task 8: M5 Orchestrator | 5-7 days | Tasks 6, 7 |
| Task 9: MCP Server + stdio | 3-4 days | Tasks 6, 7, 8 |
| Task 10: Hosted SaaS | 7-10 days | Tasks 2-9 |
| Task 11: CI/CD + Docs | 3-5 days | All tasks |
| **Total** | **~45-64 days** | |

**Recommended execution order:**
1. Tasks 1, 3, 4, 5 in parallel (scaffolding + all templates)
2. Task 2 (data pipeline — needs Task 1)
3. Tasks 6, 7 in parallel (MCP tools — need Tasks 2-5)
4. Task 8 (orchestrator — needs Tasks 6, 7)
5. Task 9 (MCP server — needs Tasks 6-8)
6. Task 10 (hosted SaaS — needs all above)
7. Task 11 (CI/CD + docs — ongoing throughout)

---

## Risk Assessment

| Risk | Impact | Mitigation |
|------|--------|------------|
| XLS-0101/0102 still in Draft — API may change | High | Track spec changes, version-tag all templates, design for easy updates |
| xrpl-wasm-stdlib is early (92 commits) — limited examples | Medium | Supplement with XLS spec examples, contribute upstream examples |
| XRPL EVM migrating from evmOS to Cosmos EVM (Paris → Prague) | Medium | Support both Solidity versions, detect and adapt |
| Hooks on testnet only (Xahau) — may not reach mainnet XRPL | Low | Keep Hooks as optional paradigm, focus on WASM + EVM |
| Fragmented documentation across 5+ sites | Low | RAG pipeline handles this — it's the core value proposition |
| Community repos may be low quality | Low | Apply same 3-layer curation policy as ARBuilder |

---

## Success Metrics

| Metric | Target | Measurement |
|--------|--------|-------------|
| Data sources ingested | 50+ | `sources.json` count |
| MCP tools functional | 23 | `tools/list` response |
| Template library | 19+ templates | Template count across all paradigms |
| RAG retrieval quality | >80% relevance on test queries | Benchmark suite |
| Code generation accuracy | Generated code compiles/runs | Compilation tests |
| Hosted service uptime | >99% | Cloudflare analytics |
| API response time | <5s for tool calls | P95 latency monitoring |
| User adoption | 100+ API keys in first month | D1 user count |

---

## References

- [ARBuilder (reference implementation)](https://github.com/Quantum3-Labs/ARBuilder)
- [XLS-0101: XRPL Smart Contracts](https://xls.xrpl.org/xls/XLS-0101-smart-contracts.html)
- [XLS-0102: WASM VM](https://xls.xrpl.org/xls/XLS-0102-wasm-vm.html)
- [xrpl-wasm-stdlib](https://github.com/ripple/xrpl-wasm-stdlib)
- [XRPL EVM Documentation](https://docs.xrplevm.org)
- [XRPL Developer Documentation](https://xrpl.org/docs)
- [XRPL Hooks](https://hooks.xrpl.org)
- [Hooks Documentation](https://xrpl-hooks.readme.io)
- [xrpl.js](https://github.com/XRPLF/xrpl.js)
- [xrpl-py](https://github.com/XRPLF/xrpl-py)
- [Axelar Documentation](https://docs.axelar.dev)
- [Ripple Open Source](https://opensource.ripple.com)
