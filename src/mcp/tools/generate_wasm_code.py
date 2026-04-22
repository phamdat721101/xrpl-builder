"""generate_wasm_code MCP Tool — generates XRPL WASM smart contract code."""

import logging
import re
from typing import Optional

from .base import BaseTool
from .get_wasm_context import GetWasmContextTool

logger = logging.getLogger(__name__)

try:
    from src.templates.wasm_templates import select_wasm_template, WasmTemplate
    HAS_TEMPLATES = True
except ImportError:
    HAS_TEMPLATES = False

try:
    from src.utils.version_manager import get_wasm_stdlib_version
except ImportError:
    def get_wasm_stdlib_version(): return "0.1"

WASM_SYSTEM_PROMPT = """\
You are an expert XRPL WASM smart contract developer.
Generate Rust code targeting wasm32-unknown-unknown for the XRPL ledger.

RULES:
- Use #![no_std] and xrpl_wasm_stdlib::prelude::*
- Use #[no_mangle] pub extern "C" for all public functions
- Use ContractData::set/get for persistent storage
- Use ContractCall::dispatch for function routing
- Use emit_event for events
- Use ContractCall::caller() for msg.sender equivalent
- No floating point; deterministic execution only
- Include a dispatch() function routing all public methods
- Cargo.toml must have xrpl-wasm-stdlib dependency and crate-type = ["cdylib"]

XLS-0101 constraints: max WASM bytecode size, gas metering.
"""


class GenerateWasmCodeTool(BaseTool):
    """Generates XRPL WASM smart contract code using templates + RAG + LLM."""

    def __init__(self, context_tool: Optional[GetWasmContextTool] = None, **kwargs):
        super().__init__(**kwargs)
        self.context_tool = context_tool

    def execute(self, prompt: str, context_query: Optional[str] = None,
                contract_type: Optional[str] = None, include_tests: bool = False,
                temperature: float = 0.2, target_version: Optional[str] = None, **kwargs) -> dict:
        if not prompt or not prompt.strip():
            return {"error": "Prompt is required"}

        # 1. Select template
        template = None
        template_name = "none"
        if HAS_TEMPLATES:
            template = select_wasm_template(prompt)
            template_name = template.name

        # 2. Get RAG context
        rag_context = ""
        if self.context_tool:
            try:
                ctx_result = self.context_tool.execute(query=context_query or prompt, n_results=3)
                if ctx_result.get("contexts"):
                    rag_context = "\n\n".join(c["content"] for c in ctx_result["contexts"][:3])
            except Exception:
                pass

        # 3. Build LLM prompt
        system = WASM_SYSTEM_PROMPT
        if rag_context:
            system += f"\n\nReference context:\n{rag_context}"

        user_msg = prompt
        if template:
            user_msg += f"\n\nBase template ({template_name}):\n```rust\n{template.lib_rs}\n```"
            user_msg += f"\n\nCargo.toml:\n```toml\n{template.cargo_toml}\n```"
        if include_tests:
            user_msg += "\n\nAlso generate #[cfg(test)] module with unit tests."

        # 4. Call LLM
        response = self._call_llm([
            {"role": "system", "content": system},
            {"role": "user", "content": user_msg},
        ], temperature=temperature)

        if not response:
            return {"error": "LLM returned empty response"}

        # 5. Post-process: extract code blocks
        files = {}
        code = response

        rust_match = re.search(r"```rust\n(.*?)```", response, re.DOTALL)
        if rust_match:
            code = rust_match.group(1).strip()

        toml_match = re.search(r"```toml\n(.*?)```", response, re.DOTALL)
        cargo_toml = toml_match.group(1).strip() if toml_match else (template.cargo_toml if template else None)

        # Ensure xrpl-wasm-stdlib in Cargo.toml
        if cargo_toml and "xrpl-wasm-stdlib" not in cargo_toml:
            cargo_toml = cargo_toml.replace("[dependencies]",
                                            '[dependencies]\nxrpl-wasm-stdlib = "0.1"')

        files["src/lib.rs"] = code
        if cargo_toml:
            files["Cargo.toml"] = cargo_toml

        return {"code": code, "files": files, "template_used": template_name,
                "include_tests": include_tests}
