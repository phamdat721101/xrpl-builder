"""get_wasm_context MCP Tool — retrieves WASM docs/code from RAG database."""

import math
from pathlib import Path
from typing import Optional

from src.embeddings.vectordb import VectorDB
from src.mcp.tools.base import BaseTool

try:
    from src.embeddings.reranker import HybridReranker
except ImportError:
    HybridReranker = None


class GetWasmContextTool(BaseTool):
    """Retrieves relevant XRPL WASM documentation and code examples via hybrid search."""

    def __init__(self, vectordb: Optional[VectorDB] = None, collection_name: str = "xrplbuilder",
                 use_reranking: bool = True, **kwargs):
        super().__init__(**kwargs)
        self.vectordb = vectordb or VectorDB(collection_name=collection_name)
        self.use_reranking = use_reranking
        self.reranker = HybridReranker(use_cross_encoder=True, use_mmr=True) if use_reranking and HybridReranker else None

    def execute(self, query: str, n_results: int = 5, content_type: str = "all",
                rerank: bool = True, target_version: Optional[str] = None, **kwargs) -> dict:
        if not query or not query.strip():
            return {"error": "Query is required and cannot be empty"}
        query = query.strip()
        n_results = max(1, min(20, n_results))

        try:
            if self.vectordb.collection.count() == 0:
                return {"error": "Collection is empty", "contexts": [], "total_results": 0, "query": query}
        except Exception as e:
            return {"error": f"Retrieval failed: {e}"}

        where_filter = None
        if content_type == "docs":
            where_filter = {"type": {"$eq": "documentation"}}
        elif content_type == "code":
            where_filter = {"type": {"$eq": "code"}}

        # Add paradigm filter for WASM
        wasm_filter = {"paradigm": {"$eq": "wasm"}}
        if where_filter:
            where_filter = {"$and": [where_filter, wasm_filter]}
        else:
            where_filter = wasm_filter

        try:
            fetch_count = n_results * 3 if rerank and self.reranker else n_results
            if self.use_reranking and rerank and hasattr(self.vectordb, 'hybrid_search'):
                raw = self.vectordb.hybrid_search(query_text=query, n_results=fetch_count,
                                                   where=where_filter, alpha=0.5, use_bm25=True,
                                                   target_version=target_version)
            else:
                raw = self.vectordb.query(query_text=query, n_results=fetch_count, where=where_filter)

            contexts = self._process_results(raw, n_results, query, rerank)
            return {"contexts": contexts, "total_results": len(contexts), "query": query}
        except Exception as e:
            return {"error": f"Retrieval failed: {e}"}

    def _process_results(self, raw: dict, n_results: int, query: str, rerank: bool) -> list[dict]:
        if not raw or not raw.get("ids") or not raw["ids"][0]:
            return []
        docs, metas, dists = raw["documents"][0], raw["metadatas"][0], raw["distances"][0]

        if rerank and self.reranker and docs:
            reranked = self.reranker.rerank(query=query, documents=docs, embeddings=None,
                                            query_embedding=None, top_k=n_results)
            contexts = []
            for item in reranked:
                idx = item.get("original_index", item.get("index", 0))
                if idx >= len(docs):
                    continue
                score = item.get("cross_encoder_score", item.get("relevance_score", 0.5))
                relevance = 1.0 / (1.0 + math.exp(-float(score)))
                contexts.append(self._build_context(docs[idx], metas[idx] if idx < len(metas) else {},
                                                     dists[idx] if idx < len(dists) else 1.0, relevance))
            return contexts

        return [self._build_context(docs[i], metas[i] if i < len(metas) else {},
                                     dists[i], max(0.0, 1.0 - dists[i] / 2.0))
                for i in range(min(n_results, len(docs)))]

    def _build_context(self, content: str, metadata: dict, distance: float, relevance: float) -> dict:
        ctype = metadata.get("type", "code" if "fn " in content else "docs")
        return {
            "content": content, "source": metadata.get("source", "unknown"),
            "type": ctype, "relevance_score": round(relevance, 3),
            "metadata": {"title": metadata.get("title", ""), "language": metadata.get("language"),
                         "category": metadata.get("category", "")},
        }
