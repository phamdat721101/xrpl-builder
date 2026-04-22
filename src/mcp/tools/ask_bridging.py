"""Q&A tool for XRPL cross-chain bridging questions."""

from typing import Any
from .base import BaseTool

BRIDGE_KNOWLEDGE = {
    "axelar": {
        "description": "Axelar Network — cross-chain bridge for XRPL",
        "mechanism": "Deposit address pattern: get deposit address, send XRP, receive on destination",
        "sdk": "@axelar-network/axelarjs-sdk",
        "supported": ["Ethereum", "Polygon", "Avalanche", "BNB Chain"],
        "time": "~5-20 minutes depending on destination chain",
    },
    "ibc": {
        "description": "Inter-Blockchain Communication for Cosmos ecosystem",
        "mechanism": "sendIbcTokens via @cosmjs/stargate with channel and timeout",
        "supported": ["Osmosis", "Cosmos Hub", "other IBC-enabled chains"],
        "sdk": "@cosmjs/stargate, @cosmjs/proto-signing",
        "time": "~30 seconds to a few minutes",
    },
    "wormhole": {
        "description": "Wormhole — generic message passing bridge",
        "mechanism": "Lock-and-mint via Guardian network attestations",
        "notes": "Check Wormhole docs for XRPL integration status",
    },
    "gmp": {
        "description": "General Message Passing via Axelar",
        "mechanism": "callContract on source → _execute on destination",
        "contracts": "AxelarExecutable base contract + IAxelarGasService",
        "use_cases": ["Cross-chain contract calls", "Cross-chain governance", "Multi-chain dApps"],
    },
}


class AskBridgingTool(BaseTool):
    """Answer questions about XRPL cross-chain bridging."""

    name = "ask_bridging"
    description = "Answer questions about XRPL bridging: Axelar, IBC, Wormhole, GMP."
    input_schema = {
        "type": "object",
        "properties": {
            "question": {"type": "string", "description": "Question about XRPL bridging"},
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
        for topic, info in BRIDGE_KNOWLEDGE.items():
            if topic in q_lower:
                relevant.append((topic, info))

        if relevant:
            context = "\n".join(f"[{t}]: {info}" for t, info in relevant)
            messages = [
                {"role": "system", "content": f"You are an XRPL cross-chain bridging expert. Use this knowledge:\n{context}"},
                {"role": "user", "content": question},
            ]
        else:
            messages = [
                {"role": "system", "content": "You are an XRPL cross-chain bridging expert. Cover Axelar, IBC, Wormhole, and GMP."},
                {"role": "user", "content": question},
            ]

        answer = self._call_llm(messages)
        topic = relevant[0][0] if relevant else "general"
        return {"answer": answer, "topic": topic}
