"""Generate IBC transfer code for XRPL to Cosmos chains."""

from typing import Any
from .base import BaseTool
from ...templates.bridge_templates import select_bridge_template

IBC_SYSTEM = """You are an expert in IBC (Inter-Blockchain Communication) for XRPL.

Rules:
- Use @cosmjs/stargate for IBC transfers
- Destination chain: {destination_chain}
- Token: {token}
- Use sendIbcTokens with proper channel, timeout, and memo
- Handle wallet setup with DirectSecp256k1HdWallet

{template_context}

Generate complete IBC transfer code based on the user's request."""


class GenerateIbcCodeTool(BaseTool):
    """Generate IBC transfer code for XRPL to Cosmos chains."""

    name = "generate_ibc_code"
    description = "Generate IBC transfer code from XRPL to Cosmos chains like Osmosis."
    input_schema = {
        "type": "object",
        "properties": {
            "prompt": {"type": "string", "description": "Description of the IBC transfer"},
            "destination_chain": {"type": "string", "default": "osmosis"},
            "token": {"type": "string", "default": "XRP"},
        },
        "required": ["prompt"],
    }

    def execute(self, **kwargs) -> dict[str, Any]:
        prompt = kwargs.get("prompt", "")
        destination_chain = kwargs.get("destination_chain", "osmosis")
        token = kwargs.get("token", "XRP")

        if err := self._validate_required(kwargs, ["prompt"]):
            return {"error": err}

        template = select_bridge_template("ibc cosmos " + prompt)

        template_context = f"Reference template ({template.name}):\n"
        for fname, content in template.files.items():
            template_context += f"\n--- {fname} ---\n{content}\n"

        messages = [
            {"role": "system", "content": IBC_SYSTEM.format(
                destination_chain=destination_chain, token=token, template_context=template_context,
            )},
            {"role": "user", "content": prompt},
        ]

        code = self._call_llm(messages)
        return {"code": code, "files": template.files}
