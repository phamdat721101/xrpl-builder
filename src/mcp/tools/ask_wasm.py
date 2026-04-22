"""ask_wasm MCP Tool — answers XRPL WASM development questions."""

import re
from typing import Optional

from .base import BaseTool
from .get_wasm_context import GetWasmContextTool

WASM_KNOWLEDGE = {
    "contract_data": "Use ContractData::set(key, &value) and ContractData::get(key) for persistent key-value storage. Keys are byte slices.",
    "contract_call": "Use ContractCall::dispatch() for routing, ContractCall::caller() for sender, ContractCall::args::<T>() for decoding arguments, ContractCall::return_value() for returns.",
    "events": 'Use emit_event("EventName", &data_bytes) to emit events from WASM contracts.',
    "abi": "WASM contracts use binary-encoded ABI stored on-chain. Generate JSON ABI for client integration with function names, inputs, and outputs.",
    "deployment": "Build with cargo build --target wasm32-unknown-unknown --release. Deploy via ContractCreate transaction using xrpl.js. The WASM binary is hex-encoded in ContractCode field.",
    "testing": "Use cargo test for unit tests with #[cfg(test)] modules. Integration tests use xrpl.js against testnet with ContractCall transactions.",
    "debugging": "Check cargo build errors first. Verify #![no_std], no floating point, deterministic execution. Use emit_event for debug logging on-chain.",
}

TOPIC_KEYWORDS = {
    "contract_data": ["storage", "persist", "state", "contractdata", "key-value", "set", "get"],
    "contract_call": ["dispatch", "routing", "caller", "args", "return_value", "function call"],
    "events": ["event", "emit", "log", "emit_event"],
    "abi": ["abi", "interface", "json abi", "function signature"],
    "deployment": ["deploy", "contractcreate", "submit", "upload", "wasm binary"],
    "testing": ["test", "unit test", "integration", "cargo test"],
    "debugging": ["debug", "error", "fix", "troubleshoot", "compile error"],
}

ASK_SYSTEM_PROMPT = """\
You are an expert XRPL WASM smart contract developer and educator.

KEY PATTERNS:
- Storage: ContractData::set(key, &value) / ContractData::get(key)
- Dispatch: ContractCall::dispatch(&[("method", fn_ptr)])
- Caller: ContractCall::caller()
- Events: emit_event("Name", &data)
- All public fns: #[no_mangle] pub extern "C" fn name()
- Must use #![no_std] with xrpl_wasm_stdlib::prelude::*
- Build: cargo build --target wasm32-unknown-unknown --release
- Deploy: ContractCreate tx via xrpl.js
- XLS-0101: WASM bytecode size limits, gas metering
- No floating point, deterministic execution only
"""


class AskWasmTool(BaseTool):
    """Answers questions about XRPL WASM smart contract development."""

    def __init__(self, context_tool: Optional[GetWasmContextTool] = None, **kwargs):
        super().__init__(**kwargs)
        self.context_tool = context_tool

    def execute(self, question: str, question_type: str = "general", **kwargs) -> dict:
        if not question or not question.strip():
            return {"error": "Question is required"}

        # Detect topic
        topic = self._detect_topic(question)
        knowledge = WASM_KNOWLEDGE.get(topic, "")

        # Get RAG context
        sources = []
        rag_context = ""
        if self.context_tool:
            try:
                ctx = self.context_tool.execute(query=question, n_results=3)
                if ctx.get("contexts"):
                    rag_context = "\n\n".join(c["content"] for c in ctx["contexts"][:3])
                    sources = [c["source"] for c in ctx["contexts"][:3]]
            except Exception:
                pass

        # Build prompt
        system = ASK_SYSTEM_PROMPT
        if knowledge:
            system += f"\n\nRelevant knowledge:\n{knowledge}"
        if rag_context:
            system += f"\n\nReference context:\n{rag_context}"

        answer = self._call_llm([
            {"role": "system", "content": system},
            {"role": "user", "content": question},
        ], temperature=0.3)

        return {"answer": answer or "Unable to generate answer.", "sources": sources, "topic": topic}

    def _detect_topic(self, question: str) -> str:
        lower = question.lower()
        best, best_count = "general", 0
        for topic, keywords in TOPIC_KEYWORDS.items():
            count = sum(1 for kw in keywords if kw in lower)
            if count > best_count:
                best, best_count = topic, count
        return best
