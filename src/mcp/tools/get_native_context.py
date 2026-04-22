"""RAG context retrieval for native XRPL."""

from typing import Any
from .base import BaseTool


class GetNativeContextTool(BaseTool):
    """Retrieve relevant native XRPL documentation context via RAG."""

    name = "get_native_context"
    description = "Retrieve relevant native XRPL documentation and code context."
    input_schema = {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "Search query"},
            "n_results": {"type": "integer", "default": 5},
            "content_type": {"type": "string", "default": "all", "enum": ["all", "docs", "code"]},
        },
        "required": ["query"],
    }

    def __init__(self, vectordb=None, **kwargs):
        super().__init__(**kwargs)
        self.vectordb = vectordb

    def execute(self, **kwargs) -> dict[str, Any]:
        query = kwargs.get("query", "").strip()
        n_results = kwargs.get("n_results", 5)
        content_type = kwargs.get("content_type", "all")

        if not query:
            return {"error": "Query is required"}

        if not self.vectordb:
            return {"contexts": [], "total_results": 0, "note": "No vector database configured"}

        try:
            where_filter = {"paradigm": "native"}
            if content_type != "all":
                where_filter["type"] = content_type

            results = self.vectordb.query(
                query_texts=[query],
                n_results=n_results,
                where=where_filter,
            )

            contexts = []
            if results and results.get("documents"):
                for i, doc in enumerate(results["documents"][0]):
                    meta = results["metadatas"][0][i] if results.get("metadatas") else {}
                    dist = results["distances"][0][i] if results.get("distances") else None
                    contexts.append({"content": doc, "metadata": meta, "distance": dist})

            return {"contexts": contexts, "total_results": len(contexts)}
        except Exception as e:
            return {"contexts": [], "total_results": 0, "error": str(e)}
