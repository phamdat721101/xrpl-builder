"""Generate cross-chain bridge code for XRPL."""

from typing import Any
from .base import BaseTool
from ...templates.bridge_templates import select_bridge_template, get_bridge_template

BRIDGE_SYSTEM = """You are an expert in XRPL cross-chain bridging.

Supported bridges:
- Axelar: XRP bridging to EVM chains via deposit address pattern
- Axelar GMP: General Message Passing between XRPL EVM and other chains
- IBC: Inter-Blockchain Communication for Cosmos ecosystem

{template_context}

Generate complete, working bridge code based on the user's request."""


class GenerateBridgeCodeTool(BaseTool):
    """Generate cross-chain bridge code for XRPL."""

    name = "generate_bridge_code"
    description = "Generate cross-chain bridge code: Axelar, GMP, IBC for XRPL."
    input_schema = {
        "type": "object",
        "properties": {
            "prompt": {"type": "string", "description": "Description of the bridge functionality"},
            "bridge_type": {"type": "string", "default": "xrp_to_evm", "description": "Bridge type"},
        },
        "required": ["prompt"],
    }

    def execute(self, **kwargs) -> dict[str, Any]:
        prompt = kwargs.get("prompt", "")
        bridge_type = kwargs.get("bridge_type", "xrp_to_evm")

        if err := self._validate_required(kwargs, ["prompt"]):
            return {"error": err}

        template = select_bridge_template(prompt)

        template_context = f"Reference template ({template.name}):\n"
        for fname, content in template.files.items():
            template_context += f"\n--- {fname} ---\n{content}\n"

        messages = [
            {"role": "system", "content": BRIDGE_SYSTEM.format(template_context=template_context)},
            {"role": "user", "content": prompt},
        ]

        code = self._call_llm(messages)
        return {"code": code, "files": template.files, "bridge_type": bridge_type}
