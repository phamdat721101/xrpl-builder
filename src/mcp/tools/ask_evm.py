"""Q&A tool for XRPL EVM Sidechain questions."""

from typing import Any
from .base import BaseTool

EVM_KNOWLEDGE = {
    "deployment": {
        "description": "Deploy contracts to XRPL EVM Sidechain",
        "mainnet": {"rpc": "https://rpc.xrplevm.org", "chainId": 1440002},
        "testnet": {"rpc": "https://rpc.testnet.xrplevm.org", "chainId": 1440001},
        "tools": ["Hardhat", "Foundry", "Remix"],
    },
    "solidity_version": {
        "description": "Supported Solidity versions",
        "recommended": "0.8.24",
        "range": "0.8.x (up to 0.8.24)",
        "notes": "Use OpenZeppelin 5.x for 0.8.20+",
    },
    "gas": {
        "description": "Gas and fees on XRPL EVM Sidechain",
        "token": "XRP (bridged as native gas token)",
        "notes": "Gas prices are generally lower than Ethereum mainnet",
    },
    "metamask": {
        "description": "MetaMask configuration for XRPL EVM",
        "mainnet": {"name": "XRPL EVM Mainnet", "rpc": "https://rpc.xrplevm.org", "chainId": 1440002, "symbol": "XRP", "explorer": "https://explorer.xrplevm.org"},
        "testnet": {"name": "XRPL EVM Testnet", "rpc": "https://rpc.testnet.xrplevm.org", "chainId": 1440001, "symbol": "XRP", "explorer": "https://explorer.testnet.xrplevm.org"},
    },
    "hardhat": {
        "description": "Hardhat setup for XRPL EVM",
        "config": "Set network RPC to https://rpc.testnet.xrplevm.org, chainId 1440001",
        "plugins": ["@nomicfoundation/hardhat-toolbox", "@openzeppelin/hardhat-upgrades"],
    },
    "foundry": {
        "description": "Foundry setup for XRPL EVM",
        "deploy_cmd": "forge create --rpc-url https://rpc.testnet.xrplevm.org --private-key $PK src/Contract.sol:Contract",
        "test_cmd": "forge test",
    },
}


class AskEvmTool(BaseTool):
    """Answer questions about the XRPL EVM Sidechain."""

    name = "ask_evm"
    description = "Answer questions about the XRPL EVM Sidechain."
    input_schema = {
        "type": "object",
        "properties": {
            "question": {"type": "string", "description": "Question about XRPL EVM"},
            "question_type": {"type": "string", "default": "general"},
        },
        "required": ["question"],
    }

    def execute(self, **kwargs) -> dict[str, Any]:
        question = kwargs.get("question", "").strip()
        if not question:
            return {"error": "Question is required"}

        q_lower = question.lower()
        relevant = []
        for topic, info in EVM_KNOWLEDGE.items():
            if topic in q_lower or any(w in q_lower for w in topic.split("_")):
                relevant.append((topic, info))

        if relevant:
            context = "\n".join(f"[{t}]: {info}" for t, info in relevant)
            messages = [
                {"role": "system", "content": f"You are an XRPL EVM Sidechain expert. Use this knowledge:\n{context}"},
                {"role": "user", "content": question},
            ]
        else:
            messages = [
                {"role": "system", "content": "You are an XRPL EVM Sidechain expert. Mainnet chainId=1440002, Testnet chainId=1440001. RPC: https://rpc.xrplevm.org (mainnet), https://rpc.testnet.xrplevm.org (testnet)."},
                {"role": "user", "content": question},
            ]

        answer = self._call_llm(messages)
        topic = relevant[0][0] if relevant else "general"
        return {"answer": answer, "topic": topic}
