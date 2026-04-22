"""get_workflow MCP Tool — returns XRPL WASM build/deploy/test workflows."""

from typing import Optional
from .base import BaseTool
from ..resources import WASM_BUILD_WORKFLOW, WASM_DEPLOY_WORKFLOW, WASM_TEST_WORKFLOW, NETWORK_CONFIGS


class GetWasmWorkflowTool(BaseTool):
    """Returns step-by-step workflow commands for WASM contract build/deploy/test."""

    def execute(self, workflow_type: str, network: str = "testnet", **kwargs) -> dict:
        result = {"workflow_type": workflow_type, "network": network}

        if workflow_type in ("build", "all"):
            result["build"] = {
                **WASM_BUILD_WORKFLOW,
                "quick_commands": {
                    "install_target": "rustup target add wasm32-unknown-unknown",
                    "build_release": "cargo build --target wasm32-unknown-unknown --release",
                    "build_debug": "cargo build --target wasm32-unknown-unknown",
                },
            }

        if workflow_type in ("deploy", "all"):
            net_cfg = NETWORK_CONFIGS.get("networks", {}).get(network, {})
            result["deploy"] = {
                **WASM_DEPLOY_WORKFLOW,
                "target_network": net_cfg,
                "quick_commands": {
                    "build": "cargo build --target wasm32-unknown-unknown --release",
                    "deploy_js": """const xrpl = require('xrpl');
const fs = require('fs');
const wasm = fs.readFileSync('target/wasm32-unknown-unknown/release/contract.wasm');
const tx = { TransactionType: 'ContractCreate', Account: wallet.address, ContractCode: wasm.toString('hex') };
const result = await client.submitAndWait(tx, { wallet });""",
                },
            }

        if workflow_type in ("test", "all"):
            result["test"] = {
                **WASM_TEST_WORKFLOW,
                "quick_commands": {
                    "unit_tests": "cargo test",
                    "with_output": "cargo test -- --nocapture",
                    "specific": "cargo test test_function_name",
                },
            }

        return result
