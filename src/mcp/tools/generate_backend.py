"""Generate backend code for XRPL dApps."""

from typing import Any, Optional
from .base import BaseTool
from ...templates.backend_templates import select_backend_template, BackendTemplate


class GenerateBackendTool(BaseTool):
    name = "generate_backend"
    description = "Generate TypeScript backend for XRPL dApps (NestJS or Express with xrpl.js)."

    input_schema = {
        "type": "object",
        "properties": {
            "prompt": {"type": "string", "description": "Backend description"},
            "framework": {"type": "string", "enum": ["nestjs", "express"], "default": "nestjs"},
            "contract_abi": {"type": "string", "description": "Contract ABI JSON string"},
        },
        "required": ["prompt"],
    }

    def execute(self, **kwargs) -> dict[str, Any]:
        prompt = kwargs.get("prompt", "")
        framework = kwargs.get("framework", "nestjs")
        contract_abi = kwargs.get("contract_abi")

        if not prompt:
            return {"error": "prompt is required"}

        template = select_backend_template(prompt if framework == "nestjs" else "express " + prompt)
        files = dict(template.files)

        # ABI injection
        if contract_abi:
            for path, content in list(files.items()):
                if "__ABI_PLACEHOLDER__" in content:
                    files[path] = content.replace("__ABI_PLACEHOLDER__", contract_abi)

        return {"files": files, "framework": template.framework}
