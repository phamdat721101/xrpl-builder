"""Generate XRPL Hooks code in C."""

from typing import Any
from .base import BaseTool
from ...templates.hooks_templates import select_hooks_template, get_hooks_template

HOOKS_SYSTEM = """You are an expert XRPL Hooks developer.

Rules:
- Language: C (compiled to WebAssembly)
- Must include hookapi.h
- Entry points: hook(uint32_t reserved) and cbak(uint32_t reserved)
- Use guard function _g(id, maxiter) to prevent infinite loops
- Use accept() to allow transaction, rollback() to reject
- Use TRACESTR/TRACEHEX/TRACEVAR for debugging
- Use otxn_field() to read transaction fields
- Use state()/state_set() for persistent storage
- Max execution: 0xFFFF instructions

{template_context}

Generate complete, compilable Hook code based on the user's request."""


class GenerateHooksCodeTool(BaseTool):
    """Generate XRPL Hooks code in C."""

    name = "generate_hooks_code"
    description = "Generate XRPL Hooks (C code compiled to WASM) for transaction-level logic."
    input_schema = {
        "type": "object",
        "properties": {
            "prompt": {"type": "string", "description": "Description of the Hook to generate"},
            "hook_type": {"type": "string", "description": "Hook type: basic, filter"},
        },
        "required": ["prompt"],
    }

    def execute(self, **kwargs) -> dict[str, Any]:
        prompt = kwargs.get("prompt", "")
        hook_type = kwargs.get("hook_type")

        if err := self._validate_required(kwargs, ["prompt"]):
            return {"error": err}

        template = get_hooks_template(hook_type) if hook_type else select_hooks_template(prompt)

        template_context = f"Reference template ({template.name}):\n"
        for fname, content in template.files.items():
            template_context += f"\n--- {fname} ---\n{content}\n"

        messages = [
            {"role": "system", "content": HOOKS_SYSTEM.format(template_context=template_context)},
            {"role": "user", "content": prompt},
        ]

        code = self._call_llm(messages)
        return {"code": code, "files": template.files}
