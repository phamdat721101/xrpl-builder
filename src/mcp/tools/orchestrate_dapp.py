"""Orchestrate full XRPL dApp generation."""

from typing import Any
from .base import BaseTool
from ...templates.backend_templates import select_backend_template
from ...templates.frontend_templates import NEXTJS_XRPL_TEMPLATE, NEXTJS_EVM_TEMPLATE
from ...templates.indexer_templates import select_indexer_template
from ...templates.bridge_templates import select_bridge_template
from ...templates.hooks_templates import select_hooks_template


class OrchestrateDappTool(BaseTool):
    name = "orchestrate_dapp"
    description = "Scaffold a complete XRPL dApp monorepo with contract, backend, frontend, indexer, and bridge."

    input_schema = {
        "type": "object",
        "properties": {
            "prompt": {"type": "string", "description": "dApp description"},
            "components": {
                "type": "array",
                "items": {"type": "string", "enum": ["contract", "backend", "frontend", "indexer", "bridge"]},
                "default": ["contract", "backend", "frontend"],
            },
            "contract_paradigm": {"type": "string", "enum": ["wasm", "evm", "hooks", "native"], "default": "wasm"},
            "backend_framework": {"type": "string", "enum": ["nestjs", "express"], "default": "nestjs"},
            "frontend_wallet": {"type": "string", "enum": ["xumm", "metamask"], "default": "xumm"},
        },
        "required": ["prompt"],
    }

    def execute(self, **kwargs) -> dict[str, Any]:
        prompt = kwargs.get("prompt", "")
        components = kwargs.get("components", ["contract", "backend", "frontend"])
        paradigm = kwargs.get("contract_paradigm", "wasm")
        backend_fw = kwargs.get("backend_framework", "nestjs")
        wallet = kwargs.get("frontend_wallet", "xumm")

        if not prompt:
            return {"error": "prompt is required"}

        project_name = "-".join(prompt.lower().split()[:3])[:30] or "xrpl-dapp"
        files = {}
        setup = []

        # 1. Contract
        if "contract" in components:
            contract_files = self._gen_contract(prompt, paradigm)
            for p, c in contract_files.items():
                files[f"contracts/{p}"] = c
            setup.append("cd contracts && npm install")

        # 2. Backend
        if "backend" in components:
            tmpl = select_backend_template("express " + prompt if backend_fw == "express" else prompt)
            for p, c in tmpl.files.items():
                files[f"backend/{p}"] = c
            setup.append("cd backend && npm install && npm run dev")

        # 3. Frontend
        if "frontend" in components:
            tmpl = NEXTJS_EVM_TEMPLATE if wallet == "metamask" else NEXTJS_XRPL_TEMPLATE
            for p, c in tmpl.files.items():
                files[f"frontend/{p}"] = c
            setup.append("cd frontend && npm install && npm run dev")

        # 4. Indexer (EVM only)
        if "indexer" in components and paradigm == "evm":
            tmpl = select_indexer_template(prompt)
            for p, c in tmpl.files.items():
                files[f"indexer/{p}"] = c
            setup.append("cd indexer && npm install && npm run codegen")

        # 5. Bridge
        if "bridge" in components:
            tmpl = select_bridge_template(prompt)
            for p, c in tmpl.files.items():
                files[f"bridge/{p}"] = c
            setup.append("cd bridge && npm install")

        # 6. Root scripts
        files["setup.sh"] = "#!/bin/bash\nset -e\n" + "\n".join(
            f"(cd {comp} && npm install)" for comp in components if comp != "contract"
        ) + "\necho 'Setup complete.'\n"

        files["deploy.sh"] = "#!/bin/bash\nset -e\necho 'Deploying contracts...'\ncd contracts\n"
        if paradigm == "evm":
            files["deploy.sh"] += "npx hardhat deploy --network xrpl_evm\n"
        elif paradigm == "wasm":
            files["deploy.sh"] += "cargo build --release --target wasm32-unknown-unknown\n"
        elif paradigm == "hooks":
            files["deploy.sh"] += "wasmcc -O3 hook.c -o hook.wasm\n"
        else:
            files["deploy.sh"] += "npx ts-node deploy.ts\n"

        files["start.sh"] = "#!/bin/bash\nset -e\n(cd backend && npm run dev) &\n(cd frontend && npm run dev) &\nwait\n"

        files[".env.example"] = (
            "XRPL_WSS=wss://s.altnet.rippletest.net:51233\n"
            "XRPL_SEED=sYOUR_SEED\n"
            "NEXT_PUBLIC_XUMM_API_KEY=your-xumm-api-key\n"
        )

        files["README.md"] = f"# {project_name}\n\n{prompt}\n\n## Setup\n```bash\nbash setup.sh\nbash deploy.sh\nbash start.sh\n```\n"

        return {
            "project_name": project_name,
            "files": files,
            "components": list(components),
            "setup_instructions": setup,
        }

    def _gen_contract(self, prompt: str, paradigm: str) -> dict[str, str]:
        if paradigm == "wasm":
            from ...templates.wasm_templates import select_wasm_template
            t = select_wasm_template(prompt)
            return {"Cargo.toml": t.cargo_toml, "src/lib.rs": t.lib_rs}
        elif paradigm == "evm":
            from ...templates.evm_templates import select_evm_template
            t = select_evm_template(prompt)
            return dict(t.files)
        elif paradigm == "hooks":
            t = select_hooks_template(prompt)
            return dict(t.files)
        else:  # native
            from ...templates.native_templates import select_native_template
            t = select_native_template(prompt)
            return dict(t.ts_files)
