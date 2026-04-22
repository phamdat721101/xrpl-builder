"""Generate The Graph subgraph indexer for XRPL EVM."""

from typing import Any, Optional
from .base import BaseTool
from ...templates.indexer_templates import select_indexer_template


class GenerateIndexerTool(BaseTool):
    name = "generate_indexer"
    description = "Generate The Graph subgraph for indexing XRPL EVM sidechain contracts."

    input_schema = {
        "type": "object",
        "properties": {
            "prompt": {"type": "string", "description": "Indexer description"},
            "contract_abi": {"type": "string", "description": "Contract ABI JSON string"},
            "events": {"type": "array", "items": {"type": "string"}, "description": "Event names to index"},
        },
        "required": ["prompt"],
    }

    def execute(self, **kwargs) -> dict[str, Any]:
        prompt = kwargs.get("prompt", "")
        contract_abi = kwargs.get("contract_abi")
        events = kwargs.get("events", [])

        if not prompt:
            return {"error": "prompt is required"}

        template = select_indexer_template(prompt)
        files = dict(template.files)

        # ABI injection
        if contract_abi:
            files["abis/Contract.json"] = contract_abi
            for path, content in list(files.items()):
                if "__ABI_PLACEHOLDER__" in content:
                    files[path] = content.replace("__ABI_PLACEHOLDER__", contract_abi)

        return {"files": files}
