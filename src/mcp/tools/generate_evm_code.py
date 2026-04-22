"""Generate Solidity code for XRPL EVM Sidechain."""

from typing import Any
from .base import BaseTool
from ...templates.evm_templates import select_evm_template, get_evm_template

EVM_SYSTEM_PROMPT = """You are an expert Solidity developer for the XRPL EVM Sidechain.

Rules:
- Solidity version: ≤{solidity_version}
- XRPL EVM Mainnet: chainId 1440002, RPC https://rpc.xrplevm.org
- XRPL EVM Testnet: chainId 1440001, RPC https://rpc.testnet.xrplevm.org
- Use OpenZeppelin contracts where appropriate
- Include SPDX license identifier
- Follow Checks-Effects-Interactions pattern
- Add NatSpec comments for public functions

{template_context}

Generate complete, deployable Solidity code based on the user's request."""


class GenerateEvmCodeTool(BaseTool):
    """Generate Solidity smart contract code for XRPL EVM Sidechain."""

    name = "generate_evm_code"
    description = "Generate Solidity smart contracts for the XRPL EVM Sidechain."
    input_schema = {
        "type": "object",
        "properties": {
            "prompt": {"type": "string", "description": "Description of the contract to generate"},
            "contract_type": {"type": "string", "description": "Contract type: erc20, defi, nft"},
            "solidity_version": {"type": "string", "default": "0.8.24"},
            "temperature": {"type": "number", "default": 0.2},
        },
        "required": ["prompt"],
    }

    def execute(self, **kwargs) -> dict[str, Any]:
        prompt = kwargs.get("prompt", "")
        contract_type = kwargs.get("contract_type")
        solidity_version = kwargs.get("solidity_version", "0.8.24")
        temperature = kwargs.get("temperature", 0.2)

        if err := self._validate_required(kwargs, ["prompt"]):
            return {"error": err}

        template = get_evm_template(contract_type) if contract_type else select_evm_template(prompt)

        template_context = f"Reference template ({template.name}):\n"
        for fname, content in template.files.items():
            if fname.endswith(".sol"):
                template_context += f"\n--- {fname} ---\n{content}\n"

        system = EVM_SYSTEM_PROMPT.format(
            solidity_version=solidity_version,
            template_context=template_context,
        )

        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ]

        code = self._call_llm(messages, temperature=temperature)
        return {
            "code": code,
            "files": template.files,
            "template_used": template.name,
        }
