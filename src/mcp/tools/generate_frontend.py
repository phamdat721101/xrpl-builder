"""Generate frontend code for XRPL dApps."""

from typing import Any, Optional
from .base import BaseTool
from ...templates.frontend_templates import select_frontend_template, NEXTJS_XRPL_TEMPLATE, NEXTJS_EVM_TEMPLATE


class GenerateFrontendTool(BaseTool):
    name = "generate_frontend"
    description = "Generate Next.js frontend for XRPL dApps (Xumm or MetaMask/wagmi)."

    input_schema = {
        "type": "object",
        "properties": {
            "prompt": {"type": "string", "description": "Frontend description"},
            "wallet_type": {"type": "string", "enum": ["xumm", "metamask"], "default": "xumm"},
            "contract_abi": {"type": "string", "description": "Contract ABI JSON string"},
        },
        "required": ["prompt"],
    }

    def execute(self, **kwargs) -> dict[str, Any]:
        prompt = kwargs.get("prompt", "")
        wallet_type = kwargs.get("wallet_type", "xumm")
        contract_abi = kwargs.get("contract_abi")

        if not prompt:
            return {"error": "prompt is required"}

        # Two modes: Native XRPL (xrpl.js + Xumm) or EVM (wagmi + MetaMask)
        template = NEXTJS_EVM_TEMPLATE if wallet_type == "metamask" else NEXTJS_XRPL_TEMPLATE
        files = dict(template.files)

        # ABI injection
        if contract_abi:
            for path, content in list(files.items()):
                if "__ABI_PLACEHOLDER__" in content:
                    files[path] = content.replace("__ABI_PLACEHOLDER__", contract_abi)

        return {"files": files, "wallet_type": template.wallet_type}
