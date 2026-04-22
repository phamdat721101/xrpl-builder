"""Generate test code for XRPL EVM Sidechain contracts."""

from typing import Any
from .base import BaseTool

HARDHAT_SYSTEM = """You are an expert at writing Hardhat tests for Solidity contracts on XRPL EVM Sidechain.

Rules:
- Use ethers v6 from Hardhat
- Use chai expect assertions
- Test all public functions, access control, edge cases, and reverts
- Use loadFixture for efficient test setup
- Include deployment fixture

Generate complete test file for the given contract."""

FOUNDRY_SYSTEM = """You are an expert at writing Foundry tests for Solidity contracts on XRPL EVM Sidechain.

Rules:
- Use forge-std Test base contract
- Use vm.prank, vm.expectRevert, vm.deal for test setup
- Test all public functions, access control, edge cases
- Use setUp() for deployment

Generate complete test file for the given contract."""


class GenerateEvmTestsTool(BaseTool):
    """Generate test code for XRPL EVM Sidechain smart contracts."""

    name = "generate_evm_tests"
    description = "Generate Hardhat or Foundry tests for Solidity contracts."
    input_schema = {
        "type": "object",
        "properties": {
            "contract_code": {"type": "string", "description": "Solidity contract source code"},
            "framework": {"type": "string", "default": "hardhat", "enum": ["hardhat", "foundry"]},
        },
        "required": ["contract_code"],
    }

    def execute(self, **kwargs) -> dict[str, Any]:
        contract_code = kwargs.get("contract_code", "")
        framework = kwargs.get("framework", "hardhat")

        if not contract_code.strip():
            return {"error": "contract_code is required"}

        system = HARDHAT_SYSTEM if framework == "hardhat" else FOUNDRY_SYSTEM
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": f"Generate tests for this contract:\n\n```solidity\n{contract_code}\n```"},
        ]

        test_code = self._call_llm(messages)
        return {"test_code": test_code, "framework": framework}
