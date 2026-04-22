"""Test all 23 MCP tools can be imported and have execute()."""

import pytest

from src.mcp.tools import __all__ as TOOL_EXPORTS

# All 23 tool classes (excluding BaseTool, ToolResult)
TOOL_CLASSES = [
    "GetWasmContextTool", "GenerateWasmCodeTool", "AskWasmTool",
    "GenerateWasmTestsTool", "GetWasmWorkflowTool", "ValidateWasmCodeTool",
    "GenerateEvmCodeTool", "AskEvmTool", "GetEvmContextTool",
    "GenerateEvmTestsTool", "DeployEvmGuideTool",
    "GenerateNativeCodeTool", "AskNativeTool", "GetNativeContextTool",
    "GenerateHooksCodeTool",
    "GenerateBridgeCodeTool", "GenerateIbcCodeTool", "AskBridgingTool",
    "OrchestrateDappTool", "OrchestrateHooksTool",
    "GenerateBackendTool", "GenerateFrontendTool", "GenerateIndexerTool",
]


class TestToolImports:
    @pytest.mark.parametrize("cls_name", TOOL_CLASSES)
    def test_tool_importable(self, cls_name):
        mod = __import__("src.mcp.tools", fromlist=[cls_name])
        cls = getattr(mod, cls_name)
        assert cls is not None

    @pytest.mark.parametrize("cls_name", TOOL_CLASSES)
    def test_tool_has_execute(self, cls_name):
        mod = __import__("src.mcp.tools", fromlist=[cls_name])
        cls = getattr(mod, cls_name)
        assert hasattr(cls, "execute"), f"{cls_name} missing execute()"

    def test_tool_count(self):
        tools_only = [n for n in TOOL_EXPORTS if n.endswith("Tool") and n not in ("BaseTool",)]
        assert len(tools_only) == 23

    def test_exports_all_tools(self):
        for cls_name in TOOL_CLASSES:
            assert cls_name in TOOL_EXPORTS, f"{cls_name} not in __all__"
