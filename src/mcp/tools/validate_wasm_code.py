"""validate_wasm_code MCP Tool — compile-checks WASM code via Docker."""

import logging
from typing import Optional

from .base import BaseTool

logger = logging.getLogger(__name__)

DEFAULT_CARGO_TOML = """\
[package]
name = "xrpl_contract"
version = "0.1.0"
edition = "2021"

[lib]
crate-type = ["cdylib"]

[dependencies]
xrpl-wasm-stdlib = "0.1"

[profile.release]
opt-level = "s"
lto = true
strip = true
panic = "abort"
"""


class ValidateWasmCodeTool(BaseTool):
    """Validates XRPL WASM code by running cargo build via Docker with up to 3 auto-fix attempts."""

    def __init__(self, **kwargs):
        import os
        if not os.getenv("OPENROUTER_API_KEY"):
            os.environ["OPENROUTER_API_KEY"] = "not-needed-for-validation"
        super().__init__(**kwargs)
        try:
            from src.utils.compiler_verifier import CompilerVerifier
            self.compiler = CompilerVerifier()
        except Exception:
            self.compiler = None

    def execute(self, code: str, cargo_toml: Optional[str] = None, **kwargs) -> dict:
        error = self._validate_required({"code": code}, ["code"])
        if error:
            return {"error": error}

        if not self.compiler or not self.compiler.is_available():
            return {"valid": None, "errors": [], "fixed_code": code, "skipped": True,
                    "skip_reason": "Docker not available or xrplbuilder-verify image not found."}

        cargo_toml = cargo_toml or DEFAULT_CARGO_TOML
        current_code = code

        # Up to 3 auto-fix attempts
        for attempt in range(3):
            result = self.compiler.verify_wasm(current_code, cargo_toml)
            if result.skipped:
                return {"valid": None, "errors": [], "fixed_code": current_code,
                        "skipped": True, "skip_reason": result.skip_reason}
            if result.success:
                return {"valid": True, "errors": [], "fixed_code": current_code, "skipped": False}

            errors = [e for e in result.errors if e.level == "error"]
            if not errors or attempt == 2:
                from src.utils.compiler_verifier import format_fix_guidance
                return {"valid": False, "errors": [{"code": e.code, "message": e.message,
                         "line": e.line} for e in errors],
                        "fixed_code": current_code, "skipped": False,
                        "fix_guidance": format_fix_guidance(errors), "raw_output": result.raw_output}

            # Auto-fix via LLM
            from src.utils.compiler_verifier import format_errors_for_llm
            fix_prompt = f"Fix these compilation errors:\n{format_errors_for_llm(errors)}\n\nCode:\n```rust\n{current_code}\n```\n\nReturn ONLY the fixed code in a ```rust block."
            import re
            response = self._call_llm([
                {"role": "system", "content": "You fix Rust WASM compilation errors for XRPL contracts. Return only fixed code."},
                {"role": "user", "content": fix_prompt},
            ], temperature=0.1)
            m = re.search(r"```rust\n(.*?)```", response, re.DOTALL) if response else None
            if m:
                current_code = m.group(1).strip()
            else:
                break

        return {"valid": False, "errors": [], "fixed_code": current_code, "skipped": False}
