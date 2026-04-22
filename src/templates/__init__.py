"""Templates module for XRPLBuilder.

Provides curated templates for:
- Bridge (Axelar, IBC cross-chain)
- Frontend (Next.js + XRPL native, Next.js + XRPL EVM)
- Backend (NestJS, Express with xrpl.js)
- Indexer (The Graph subgraph for XRPL EVM)
- WASM, EVM, Native, Hooks (when available)
"""

# Bridge Templates
from .bridge_templates import (
    AXELAR_BRIDGE_TEMPLATE,
    AXELAR_GMP_TEMPLATE,
    BRIDGE_TEMPLATES,
    IBC_TRANSFER_TEMPLATE,
    BridgeTemplate,
    get_bridge_template,
    list_bridge_templates,
    select_bridge_template,
)

# Frontend Templates
from .frontend_templates import (
    FRONTEND_TEMPLATES,
    NEXTJS_EVM_TEMPLATE,
    NEXTJS_XRPL_TEMPLATE,
    FrontendTemplate,
    get_frontend_template,
    list_frontend_templates,
    select_frontend_template,
)

# Backend Templates
from .backend_templates import (
    BACKEND_TEMPLATES,
    EXPRESS_XRPL_TEMPLATE,
    NESTJS_XRPL_TEMPLATE,
    BackendTemplate,
    get_backend_template,
    list_backend_templates,
    select_backend_template,
)

# Indexer Templates
from .indexer_templates import (
    EVM_SUBGRAPH_TEMPLATE,
    INDEXER_TEMPLATES,
    IndexerTemplate,
    get_indexer_template,
    list_indexer_templates,
    select_indexer_template,
)

# Optional modules (wasm, evm, native, hooks) — imported when available
try:
    from .wasm_templates import *  # noqa: F401,F403
except ImportError:
    pass

try:
    from .evm_templates import *  # noqa: F401,F403
except ImportError:
    pass

try:
    from .native_templates import *  # noqa: F401,F403
except ImportError:
    pass

try:
    from .hooks_templates import *  # noqa: F401,F403
except ImportError:
    pass

__all__ = [
    # Bridge
    "BridgeTemplate",
    "AXELAR_BRIDGE_TEMPLATE",
    "AXELAR_GMP_TEMPLATE",
    "IBC_TRANSFER_TEMPLATE",
    "BRIDGE_TEMPLATES",
    "select_bridge_template",
    "get_bridge_template",
    "list_bridge_templates",
    # Frontend
    "FrontendTemplate",
    "NEXTJS_XRPL_TEMPLATE",
    "NEXTJS_EVM_TEMPLATE",
    "FRONTEND_TEMPLATES",
    "select_frontend_template",
    "get_frontend_template",
    "list_frontend_templates",
    # Backend
    "BackendTemplate",
    "NESTJS_XRPL_TEMPLATE",
    "EXPRESS_XRPL_TEMPLATE",
    "BACKEND_TEMPLATES",
    "select_backend_template",
    "get_backend_template",
    "list_backend_templates",
    # Indexer
    "IndexerTemplate",
    "EVM_SUBGRAPH_TEMPLATE",
    "INDEXER_TEMPLATES",
    "select_indexer_template",
    "get_indexer_template",
    "list_indexer_templates",
]
