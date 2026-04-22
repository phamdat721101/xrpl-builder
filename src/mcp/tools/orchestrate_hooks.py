"""Orchestrate Hooks-based XRPL app generation."""

from typing import Any
from .base import BaseTool
from ...templates.hooks_templates import get_hooks_template, select_hooks_template, BASIC_HOOK_TEMPLATE
from ...templates.frontend_templates import NEXTJS_XRPL_TEMPLATE


class OrchestrateHooksTool(BaseTool):
    name = "orchestrate_hooks"
    description = "Scaffold a Hooks-based XRPL app with C hook code, deployment script, and optional frontend."

    input_schema = {
        "type": "object",
        "properties": {
            "prompt": {"type": "string", "description": "Hook app description"},
            "hook_type": {"type": "string", "enum": ["basic", "filter"], "default": "basic"},
            "include_frontend": {"type": "boolean", "default": False},
        },
        "required": ["prompt"],
    }

    def execute(self, **kwargs) -> dict[str, Any]:
        prompt = kwargs.get("prompt", "")
        hook_type = kwargs.get("hook_type", "basic")
        include_frontend = kwargs.get("include_frontend", False)

        if not prompt:
            return {"error": "prompt is required"}

        template = get_hooks_template(hook_type) or select_hooks_template(prompt)
        files = {}

        # Hook C code
        for path, content in template.files.items():
            files[f"hook/{path}"] = content

        # Deployment script
        files["hook/deploy.sh"] = f'''#!/bin/bash
set -e
echo "Building hook..."
wasmcc -O3 hook.c -o hook.wasm
echo "Deploying hook to XRPL..."
# Use hooks-toolkit or xrpl.js to set hook on account
echo "Hook deployed."
'''

        # Makefile
        files["hook/Makefile"] = "all:\n\twasmcc -O3 hook.c -o hook.wasm\nclean:\n\trm -f hook.wasm\n"

        setup = ["cd hook && make", "bash hook/deploy.sh"]

        if include_frontend:
            for path, content in NEXTJS_XRPL_TEMPLATE.files.items():
                files[f"frontend/{path}"] = content
            setup.append("cd frontend && npm install && npm run dev")

        return {"files": files, "setup_instructions": setup}
