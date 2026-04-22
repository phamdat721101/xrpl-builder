"""Generate native XRPL code using xrpl.js or xrpl-py."""

from typing import Any
from .base import BaseTool
from ...templates.native_templates import select_native_template, get_native_template

NATIVE_SYSTEM = """You are an expert XRPL developer.

Rules:
- Language: {language}
- For TypeScript: use xrpl.js library, async/await, proper types
- For Python: use xrpl-py library
- Testnet WebSocket: wss://s.altnet.rippletest.net:51233
- Testnet JSON-RPC: https://s.altnet.rippletest.net:51234
- Always handle client connect/disconnect
- Use submitAndWait for transaction submission

{template_context}

Generate complete, working code based on the user's request."""


class GenerateNativeCodeTool(BaseTool):
    """Generate native XRPL code with xrpl.js or xrpl-py."""

    name = "generate_native_code"
    description = "Generate native XRPL code for AMM, DEX, NFTs, escrow, payment channels."
    input_schema = {
        "type": "object",
        "properties": {
            "prompt": {"type": "string", "description": "Description of the XRPL feature to build"},
            "feature": {"type": "string", "description": "Feature type: amm, dex, nftoken, escrow, payment_channel"},
            "language": {"type": "string", "default": "typescript", "enum": ["typescript", "python"]},
        },
        "required": ["prompt"],
    }

    def execute(self, **kwargs) -> dict[str, Any]:
        prompt = kwargs.get("prompt", "")
        feature = kwargs.get("feature")
        language = kwargs.get("language", "typescript")

        if err := self._validate_required(kwargs, ["prompt"]):
            return {"error": err}

        template = get_native_template(feature) if feature else select_native_template(prompt)

        files = template.ts_files if language == "typescript" else template.py_files
        template_context = f"Reference template ({template.name}):\n"
        for fname, content in files.items():
            template_context += f"\n--- {fname} ---\n{content}\n"

        messages = [
            {"role": "system", "content": NATIVE_SYSTEM.format(language=language, template_context=template_context)},
            {"role": "user", "content": prompt},
        ]

        code = self._call_llm(messages)
        return {"code": code, "files": files, "language": language}
