"""Q&A tool for native XRPL questions."""

from typing import Any
from .base import BaseTool

NATIVE_KNOWLEDGE = {
    "amm": {
        "description": "Automated Market Maker on XRPL",
        "transactions": ["AMMCreate", "AMMDeposit", "AMMWithdraw", "AMMVote", "AMMBid"],
        "trading_fee": "0-1000 (basis points, max 1%)",
        "notes": "Native protocol-level AMM, no smart contracts needed",
    },
    "dex": {
        "description": "XRPL native decentralized exchange (order book)",
        "transactions": ["OfferCreate", "OfferCancel"],
        "features": ["Limit orders", "Auto-bridging via XRP", "Partial fills"],
        "api": "book_offers command for order book queries",
    },
    "nft": {
        "description": "Native NFTs on XRPL (NFTokens)",
        "transactions": ["NFTokenMint", "NFTokenBurn", "NFTokenCreateOffer", "NFTokenAcceptOffer", "NFTokenCancelOffer"],
        "features": ["On-ledger royalties via transfer fee", "NFTokenPage storage", "Transferable flag"],
    },
    "escrow": {
        "description": "Time-locked and conditional escrow on XRPL",
        "transactions": ["EscrowCreate", "EscrowFinish", "EscrowCancel"],
        "features": ["Time-based (FinishAfter/CancelAfter)", "Crypto-condition based"],
    },
    "payment_channels": {
        "description": "Off-ledger micropayment streaming",
        "transactions": ["PaymentChannelCreate", "PaymentChannelClaim", "PaymentChannelFund"],
        "features": ["Off-chain claims with signatures", "Settle delay for disputes"],
    },
    "wallets": {
        "description": "XRPL wallet and account management",
        "reserve": "10 XRP base reserve + 2 XRP per owned object",
        "testnet_faucet": "https://faucet.altnet.rippletest.net/accounts",
        "libraries": ["xrpl.js (TypeScript)", "xrpl-py (Python)"],
    },
}


class AskNativeTool(BaseTool):
    """Answer questions about native XRPL features."""

    name = "ask_native"
    description = "Answer questions about native XRPL features: AMM, DEX, NFTs, escrow, payment channels."
    input_schema = {
        "type": "object",
        "properties": {
            "question": {"type": "string", "description": "Question about native XRPL"},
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
        for topic, info in NATIVE_KNOWLEDGE.items():
            if topic in q_lower or any(w in q_lower for w in topic.split("_")):
                relevant.append((topic, info))

        if relevant:
            context = "\n".join(f"[{t}]: {info}" for t, info in relevant)
            messages = [
                {"role": "system", "content": f"You are an XRPL expert. Use this knowledge:\n{context}"},
                {"role": "user", "content": question},
            ]
        else:
            messages = [
                {"role": "system", "content": "You are an XRPL expert. Cover AMM, DEX, NFTokens, escrow, payment channels, wallets. Testnet: wss://s.altnet.rippletest.net:51233"},
                {"role": "user", "content": question},
            ]

        answer = self._call_llm(messages)
        topic = relevant[0][0] if relevant else "general"
        return {"answer": answer, "topic": topic}
