"""generate_tests MCP Tool — generates tests for XRPL WASM contracts."""

import re
from typing import Optional

from .base import BaseTool

SYSTEM_PROMPT = """\
You are an XRPL WASM testing expert.
Generate comprehensive Rust #[cfg(test)] tests for the provided contract.

Rules:
- Use #[cfg(test)] module with `use super::*;`
- Use #[test] attribute for each test function
- Test naming: test_<function>_<scenario>
- Test both success and failure paths
- Use assert!, assert_eq!, assert_ne! with descriptive messages
- For WASM contracts using ContractData, mock storage in tests
- One assertion per test when possible

Return ONLY the test code inside a ```rust code block."""


class GenerateWasmTestsTool(BaseTool):
    """Generates Rust #[cfg(test)] test modules for XRPL WASM contracts."""

    def execute(self, contract_code: str, test_type: str = "all", **kwargs) -> dict:
        if not contract_code or not contract_code.strip():
            return {"error": "Contract code is required"}

        type_hint = ""
        if test_type == "unit":
            type_hint = "\nFocus on unit tests for individual functions."
        elif test_type == "integration":
            type_hint = "\nFocus on integration tests testing multi-function workflows."
        elif test_type == "fuzz":
            type_hint = "\nInclude property-based/fuzz tests with random inputs."

        response = self._call_llm([
            {"role": "system", "content": SYSTEM_PROMPT + type_hint},
            {"role": "user", "content": f"Generate tests for:\n```rust\n{contract_code}\n```"},
        ], temperature=0.2)

        if not response:
            return {"error": "LLM returned empty response"}

        # Extract code block
        m = re.search(r"```rust\n(.*?)```", response, re.DOTALL)
        test_code = m.group(1).strip() if m else response.strip()

        test_count = len(re.findall(r"#\[test\]", test_code))
        return {"test_code": test_code, "test_count": test_count}
