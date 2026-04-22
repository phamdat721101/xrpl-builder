"""MCP Server for XRPLBuilder — 23 tools, 15 resources, 5 prompts."""

import json
import sys

from .prompts import PROMPTS
from .resources import RESOURCES
from .tools import (
    GetWasmContextTool, GenerateWasmCodeTool, AskWasmTool,
    GenerateWasmTestsTool, GetWasmWorkflowTool, ValidateWasmCodeTool,
    GenerateEvmCodeTool, AskEvmTool, GetEvmContextTool,
    GenerateEvmTestsTool, DeployEvmGuideTool,
    GenerateNativeCodeTool, AskNativeTool, GetNativeContextTool,
    GenerateHooksCodeTool,
    GenerateBridgeCodeTool, GenerateIbcCodeTool, AskBridgingTool,
    OrchestrateDappTool, OrchestrateHooksTool,
    GenerateBackendTool, GenerateFrontendTool, GenerateIndexerTool,
)

TOOL_DEFINITIONS = [
    # M1: WASM (6)
    {"name": "get_wasm_context", "description": "Retrieve XRPL WASM docs and code examples from knowledge base", "inputSchema": {"type": "object", "properties": {"query": {"type": "string", "description": "Search query for WASM patterns"}, "n_results": {"type": "integer", "description": "Number of results (1-20)", "default": 5}, "content_type": {"type": "string", "enum": ["all", "docs", "code"], "default": "all"}}, "required": ["query"]}},
    {"name": "generate_wasm_code", "description": "Generate XRPL WASM smart contract code from requirements", "inputSchema": {"type": "object", "properties": {"prompt": {"type": "string", "description": "Description of the contract to generate"}, "contract_type": {"type": "string", "enum": ["escrow", "amm", "token", "custom"], "default": "custom"}, "include_tests": {"type": "boolean", "default": False}}, "required": ["prompt"]}},
    {"name": "ask_wasm", "description": "Ask questions about XRPL WASM development", "inputSchema": {"type": "object", "properties": {"question": {"type": "string", "description": "Question about WASM development"}, "code_context": {"type": "string", "description": "Optional code snippet for context"}, "question_type": {"type": "string", "enum": ["concept", "debugging", "howto", "general"], "default": "general"}}, "required": ["question"]}},
    {"name": "generate_wasm_tests", "description": "Generate tests for XRPL WASM contracts", "inputSchema": {"type": "object", "properties": {"contract_code": {"type": "string", "description": "Contract code to test"}, "test_framework": {"type": "string", "enum": ["rust_native", "wasm_bindgen"], "default": "rust_native"}}, "required": ["contract_code"]}},
    {"name": "get_wasm_workflow", "description": "Get WASM build/deploy/test workflow steps", "inputSchema": {"type": "object", "properties": {"workflow_type": {"type": "string", "enum": ["build", "deploy", "test", "all"], "description": "Workflow type"}, "network": {"type": "string", "enum": ["testnet", "devnet", "mainnet"], "default": "testnet"}}, "required": ["workflow_type"]}},
    {"name": "validate_wasm_code", "description": "Compile-check WASM Rust code and return errors with fix guidance", "inputSchema": {"type": "object", "properties": {"code": {"type": "string", "description": "Rust source code to validate"}, "cargo_toml": {"type": "string", "description": "Optional Cargo.toml content"}}, "required": ["code"]}},
    # M2: EVM (5)
    {"name": "generate_evm_code", "description": "Generate Solidity code for XRPL EVM sidechain", "inputSchema": {"type": "object", "properties": {"prompt": {"type": "string", "description": "Description of the contract"}, "contract_type": {"type": "string", "enum": ["erc20", "erc721", "erc1155", "defi", "custom"], "default": "custom"}, "include_tests": {"type": "boolean", "default": False}}, "required": ["prompt"]}},
    {"name": "ask_evm", "description": "Ask questions about XRPL EVM sidechain development", "inputSchema": {"type": "object", "properties": {"question": {"type": "string", "description": "Question about EVM development"}, "code_context": {"type": "string", "description": "Optional code for context"}}, "required": ["question"]}},
    {"name": "get_evm_context", "description": "Retrieve XRPL EVM docs and examples from knowledge base", "inputSchema": {"type": "object", "properties": {"query": {"type": "string", "description": "Search query"}, "n_results": {"type": "integer", "default": 5}}, "required": ["query"]}},
    {"name": "generate_evm_tests", "description": "Generate tests for XRPL EVM contracts", "inputSchema": {"type": "object", "properties": {"contract_code": {"type": "string", "description": "Solidity code to test"}, "test_framework": {"type": "string", "enum": ["hardhat", "foundry"], "default": "hardhat"}}, "required": ["contract_code"]}},
    {"name": "deploy_evm_guide", "description": "Get deployment guide for XRPL EVM sidechain", "inputSchema": {"type": "object", "properties": {"network": {"type": "string", "enum": ["testnet", "devnet", "mainnet"], "default": "testnet"}, "framework": {"type": "string", "enum": ["hardhat", "foundry"], "default": "hardhat"}}, "required": ["network"]}},
    # M3: Native (4)
    {"name": "generate_native_code", "description": "Generate native XRPL transaction code using xrpl.js/xrpl-py", "inputSchema": {"type": "object", "properties": {"prompt": {"type": "string", "description": "Description of the native XRPL operation"}, "language": {"type": "string", "enum": ["typescript", "python", "java"], "default": "typescript"}, "tx_type": {"type": "string", "description": "Transaction type (Payment, TrustSet, AMMCreate, etc.)"}}, "required": ["prompt"]}},
    {"name": "ask_native", "description": "Ask questions about native XRPL development", "inputSchema": {"type": "object", "properties": {"question": {"type": "string", "description": "Question about native XRPL"}, "code_context": {"type": "string", "description": "Optional code for context"}}, "required": ["question"]}},
    {"name": "get_native_context", "description": "Retrieve native XRPL docs and examples", "inputSchema": {"type": "object", "properties": {"query": {"type": "string", "description": "Search query"}, "n_results": {"type": "integer", "default": 5}}, "required": ["query"]}},
    {"name": "generate_hooks_code", "description": "Generate XRPL Hooks code in C", "inputSchema": {"type": "object", "properties": {"prompt": {"type": "string", "description": "Description of the Hook"}, "hook_type": {"type": "string", "enum": ["payment_filter", "escrow", "oracle", "custom"], "default": "custom"}}, "required": ["prompt"]}},
    # M4: Cross-Chain (3)
    {"name": "generate_bridge_code", "description": "Generate XRP bridge code for cross-chain transfers", "inputSchema": {"type": "object", "properties": {"bridge_type": {"type": "string", "enum": ["xrpl_to_evm", "evm_to_xrpl", "xchain_commit", "xchain_claim"], "description": "Bridge operation type"}, "amount": {"type": "string", "default": "10"}}, "required": ["bridge_type"]}},
    {"name": "generate_ibc_code", "description": "Generate IBC/sidechain interop code for XRPL", "inputSchema": {"type": "object", "properties": {"prompt": {"type": "string", "description": "Description of the IBC operation"}, "protocol": {"type": "string", "enum": ["xchain", "axelar", "custom"], "default": "xchain"}}, "required": ["prompt"]}},
    {"name": "ask_bridging", "description": "Ask questions about XRPL cross-chain bridging", "inputSchema": {"type": "object", "properties": {"question": {"type": "string", "description": "Question about bridging"}, "include_code_example": {"type": "boolean", "default": False}}, "required": ["question"]}},
    # M5: Orchestrator (5)
    {"name": "orchestrate_dapp", "description": "Scaffold a full XRPL dApp with contract, backend, frontend, indexer", "inputSchema": {"type": "object", "properties": {"prompt": {"type": "string", "description": "Description of the dApp"}, "components": {"type": "array", "items": {"type": "string", "enum": ["contract", "backend", "frontend", "indexer"]}, "default": ["contract", "backend", "frontend"]}, "paradigm": {"type": "string", "enum": ["wasm", "evm", "native", "hooks"], "default": "native"}, "network": {"type": "string", "default": "testnet"}}, "required": ["prompt"]}},
    {"name": "orchestrate_hooks", "description": "Scaffold XRPL Hooks project with build and deploy scripts", "inputSchema": {"type": "object", "properties": {"prompt": {"type": "string", "description": "Description of the Hooks project"}, "hook_type": {"type": "string", "enum": ["payment_filter", "escrow", "oracle", "custom"], "default": "custom"}}, "required": ["prompt"]}},
    {"name": "generate_backend", "description": "Generate backend code for XRPL dApps (NestJS/Express + xrpl.js)", "inputSchema": {"type": "object", "properties": {"prompt": {"type": "string", "description": "Description of backend functionality"}, "framework": {"type": "string", "enum": ["nestjs", "express"], "default": "nestjs"}, "contract_address": {"type": "string", "description": "Contract address to integrate"}}, "required": ["prompt"]}},
    {"name": "generate_frontend", "description": "Generate Next.js frontend for XRPL dApps", "inputSchema": {"type": "object", "properties": {"prompt": {"type": "string", "description": "Description of frontend"}, "wallet": {"type": "string", "enum": ["xumm", "metamask", "gem"], "default": "xumm"}, "paradigm": {"type": "string", "enum": ["native", "evm"], "default": "native"}}, "required": ["prompt"]}},
    {"name": "generate_indexer", "description": "Generate subgraph for indexing XRPL EVM contracts", "inputSchema": {"type": "object", "properties": {"prompt": {"type": "string", "description": "Description of indexing requirements"}, "contract_address": {"type": "string", "description": "Contract address to index"}, "template": {"type": "string", "enum": ["erc20", "erc721", "defi", "custom"], "default": "custom"}}, "required": ["prompt"]}},
]


class MCPServer:
    """MCP Server for XRPLBuilder tools."""

    def __init__(self):
        self.context_tool = GetWasmContextTool()
        self.tools = {
            # M1: WASM
            "get_wasm_context": self.context_tool,
            "generate_wasm_code": GenerateWasmCodeTool(context_tool=self.context_tool),
            "ask_wasm": AskWasmTool(context_tool=self.context_tool),
            "generate_wasm_tests": GenerateWasmTestsTool(),
            "get_wasm_workflow": GetWasmWorkflowTool(),
            "validate_wasm_code": ValidateWasmCodeTool(),
            # M2: EVM
            "generate_evm_code": GenerateEvmCodeTool(),
            "ask_evm": AskEvmTool(),
            "get_evm_context": GetEvmContextTool(),
            "generate_evm_tests": GenerateEvmTestsTool(),
            "deploy_evm_guide": DeployEvmGuideTool(),
            # M3: Native
            "generate_native_code": GenerateNativeCodeTool(),
            "ask_native": AskNativeTool(),
            "get_native_context": GetNativeContextTool(),
            "generate_hooks_code": GenerateHooksCodeTool(),
            # M4: Cross-Chain
            "generate_bridge_code": GenerateBridgeCodeTool(),
            "generate_ibc_code": GenerateIbcCodeTool(),
            "ask_bridging": AskBridgingTool(),
            # M5: Orchestrator
            "orchestrate_dapp": OrchestrateDappTool(),
            "orchestrate_hooks": OrchestrateHooksTool(),
            "generate_backend": GenerateBackendTool(),
            "generate_frontend": GenerateFrontendTool(),
            "generate_indexer": GenerateIndexerTool(),
        }
        self.resources = RESOURCES
        self.prompts = PROMPTS

    def get_tool_definitions(self) -> list[dict]:
        return TOOL_DEFINITIONS

    def get_resource_list(self) -> list[dict]:
        return [{"uri": uri, "name": r["name"], "description": r["description"], "mimeType": r["mimeType"]} for uri, r in self.resources.items()]

    def get_resource(self, uri: str) -> dict:
        if uri not in self.resources:
            return {"error": f"Resource not found: {uri}"}
        r = self.resources[uri]
        return {"uri": uri, "mimeType": r["mimeType"], "contents": [{"uri": uri, "mimeType": r["mimeType"], "text": json.dumps(r["content"], indent=2)}]}

    def get_prompt_list(self) -> list[dict]:
        return [{"name": n, "description": p["description"], "arguments": p["arguments"]} for n, p in self.prompts.items()]

    def get_prompt(self, name: str, arguments: dict = None) -> dict:
        if name not in self.prompts:
            return {"error": f"Prompt not found: {name}"}
        prompt = self.prompts[name]
        template = prompt["template"]
        if arguments:
            for k, v in arguments.items():
                template = template.replace(f"{{{k}}}", str(v))
        return {"description": prompt["description"], "messages": [{"role": "user", "content": {"type": "text", "text": template}}]}

    def execute_tool(self, tool_name: str, arguments: dict) -> dict:
        if tool_name not in self.tools:
            return {"error": f"Unknown tool: {tool_name}"}
        try:
            result = self.tools[tool_name].execute(**arguments)
        except Exception as e:
            return {"error": f"Tool execution failed: {str(e)}"}
        return result or {"error": "Tool produced no output"}

    def handle_request(self, request: dict) -> dict:
        method = request.get("method", "")

        if method == "initialize":
            return {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}, "resources": {}, "prompts": {}}, "serverInfo": {"name": "xrplbuilder", "version": "0.1.0"}}
        elif method == "tools/list":
            return {"tools": self.get_tool_definitions()}
        elif method == "tools/call":
            params = request.get("params", {})
            result = self.execute_tool(params.get("name", ""), params.get("arguments", {}))
            if "error" in result:
                return {"content": [{"type": "text", "text": f"Error: {result['error']}"}], "isError": True}
            return {"content": [{"type": "text", "text": json.dumps(result, indent=2)}]}
        elif method == "resources/list":
            return {"resources": self.get_resource_list()}
        elif method == "resources/read":
            return self.get_resource(request.get("params", {}).get("uri", ""))
        elif method == "prompts/list":
            return {"prompts": self.get_prompt_list()}
        elif method == "prompts/get":
            params = request.get("params", {})
            return self.get_prompt(params.get("name", ""), params.get("arguments", {}))
        else:
            return {"error": f"Unknown method: {method}"}

    def run_stdio(self):
        print("XRPLBuilder MCP Server started", file=sys.stderr)
        print(f"Capabilities: {len(self.tools)} tools, {len(self.resources)} resources, {len(self.prompts)} prompts", file=sys.stderr)
        for line in sys.stdin:
            request_id = None
            try:
                request = json.loads(line.strip())
                request_id = request.get("id")
                if request_id is None:
                    continue
                result = self.handle_request(request)
                if "error" in result and isinstance(result.get("error"), str):
                    response = {"jsonrpc": "2.0", "id": request_id, "error": {"code": -32600, "message": result["error"]}}
                else:
                    response = {"jsonrpc": "2.0", "id": request_id, "result": result}
                print(json.dumps(response))
                sys.stdout.flush()
            except json.JSONDecodeError as e:
                print(json.dumps({"jsonrpc": "2.0", "id": request_id, "error": {"code": -32700, "message": f"Parse error: {e}"}}))
                sys.stdout.flush()
            except Exception as e:
                print(json.dumps({"jsonrpc": "2.0", "id": request_id, "error": {"code": -32603, "message": f"Internal error: {e}"}}))
                sys.stdout.flush()


def main():
    MCPServer().run_stdio()


if __name__ == "__main__":
    main()
