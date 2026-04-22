"""MCP Tools for XRPLBuilder — 23 tools across 5 milestones."""

# M1: WASM (6)
from .get_wasm_context import GetWasmContextTool
from .generate_wasm_code import GenerateWasmCodeTool
from .ask_wasm import AskWasmTool
from .generate_tests import GenerateWasmTestsTool
from .get_workflow import GetWasmWorkflowTool
from .validate_wasm_code import ValidateWasmCodeTool
# M2: EVM (5)
from .generate_evm_code import GenerateEvmCodeTool
from .ask_evm import AskEvmTool
from .get_evm_context import GetEvmContextTool
from .generate_evm_tests import GenerateEvmTestsTool
from .deploy_evm_guide import DeployEvmGuideTool
# M3: Native (4)
from .generate_native_code import GenerateNativeCodeTool
from .ask_native import AskNativeTool
from .get_native_context import GetNativeContextTool
from .generate_hooks_code import GenerateHooksCodeTool
# M4: Cross-Chain (3)
from .generate_bridge_code import GenerateBridgeCodeTool
from .generate_ibc_code import GenerateIbcCodeTool
from .ask_bridging import AskBridgingTool
# M5: Orchestrator (5)
from .orchestrate_dapp import OrchestrateDappTool
from .orchestrate_hooks import OrchestrateHooksTool
from .generate_backend import GenerateBackendTool
from .generate_frontend import GenerateFrontendTool
from .generate_indexer import GenerateIndexerTool
# Base
from .base import BaseTool, ToolResult

__all__ = [
    "BaseTool", "ToolResult",
    # M1: WASM
    "GetWasmContextTool", "GenerateWasmCodeTool", "AskWasmTool",
    "GenerateWasmTestsTool", "GetWasmWorkflowTool", "ValidateWasmCodeTool",
    # M2: EVM
    "GenerateEvmCodeTool", "AskEvmTool", "GetEvmContextTool",
    "GenerateEvmTestsTool", "DeployEvmGuideTool",
    # M3: Native
    "GenerateNativeCodeTool", "AskNativeTool", "GetNativeContextTool",
    "GenerateHooksCodeTool",
    # M4: Cross-Chain
    "GenerateBridgeCodeTool", "GenerateIbcCodeTool", "AskBridgingTool",
    # M5: Orchestrator
    "OrchestrateDappTool", "OrchestrateHooksTool",
    "GenerateBackendTool", "GenerateFrontendTool", "GenerateIndexerTool",
]
