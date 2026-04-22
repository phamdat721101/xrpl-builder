"""
Reranking module for XRPLBuilder.
Category boosts: wasm=1.3, evm=1.2, native=1.2, hooks=1.1.
"""

import os
from typing import Optional

import httpx
import numpy as np
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential

from .embedder import EmbeddingClient

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "deepseek/deepseek-chat")
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")
DEFAULT_CROSS_ENCODER = os.getenv("DEFAULT_CROSS_ENCODER", "nvidia/llama-3.2-nv-rerankqa-1b-v2")

# XRPL category boosts for reranking
XRPL_CATEGORY_BOOSTS = {
    "wasm": 1.3,
    "evm": 1.2,
    "native": 1.2,
    "hooks": 1.1,
    "bridge": 1.0,
    "community": 0.9,
}


class Reranker:
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None, base_url: str = "https://openrouter.ai/api/v1"):
        self.api_key = api_key or OPENROUTER_API_KEY
        self.model = model or DEFAULT_MODEL
        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY is required")
        self.client = httpx.Client(
            base_url=base_url,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/xrplbuilder",
                "X-Title": "XRPLBuilder",
            },
            timeout=60.0,
        )

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def rerank(self, query: str, documents: list[str], top_k: int = 5) -> list[dict]:
        if not documents:
            return []

        docs_text = "\n\n".join(f"[Document {i+1}]\n{doc[:1500]}" for i, doc in enumerate(documents))
        prompt = (
            f"You are a relevance scoring assistant. Score each document's relevance to the query (0-10).\n\n"
            f"Query: {query}\n\nDocuments:\n{docs_text}\n\n"
            f"Respond with ONLY a JSON array of scores: [7, 3, 9, ...]"
        )

        response = self.client.post("/chat/completions", json={
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0, "max_tokens": 200,
        })
        response.raise_for_status()

        import json, re
        content = response.json()["choices"][0]["message"]["content"].strip()
        try:
            match = re.search(r"\[[\d\s,\.]+\]", content)
            scores = json.loads(match.group()) if match else json.loads(content)
            while len(scores) < len(documents):
                scores.append(5)
        except (json.JSONDecodeError, ValueError):
            scores = [5] * len(documents)

        results = [{"index": i, "document": doc, "score": float(scores[i]) if i < len(scores) else 5.0}
                    for i, doc in enumerate(documents)]
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]

    def close(self):
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


class CrossEncoderReranker:
    def __init__(self, model_name: str = DEFAULT_CROSS_ENCODER, api_key: Optional[str] = None):
        self.model_name = model_name
        self.api_key = api_key or NVIDIA_API_KEY
        self.available = bool(self.api_key)
        slug = model_name.split("/")[-1].replace(".", "_")
        self.invoke_url = os.getenv("NVIDIA_RERANK_URL", f"https://ai.api.nvidia.com/v1/retrieval/nvidia/{slug}/reranking")
        self.client = httpx.Client(
            headers={"Authorization": f"Bearer {self.api_key}", "Accept": "application/json", "Content-Type": "application/json"},
            timeout=60.0,
        ) if self.available else None

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def rerank(self, query: str, documents: list[str], top_k: int = 5) -> list[dict]:
        if not documents:
            return []
        if not self.available:
            return [{"index": i, "document": d, "score": 0.5} for i, d in enumerate(documents[:top_k])]

        try:
            r = self.client.post(self.invoke_url, json={
                "model": self.model_name,
                "query": {"text": query},
                "passages": [{"text": d} for d in documents],
            })
            r.raise_for_status()
            rankings = r.json().get("rankings", [])
        except Exception:
            return [{"index": i, "document": d, "score": 0.5} for i, d in enumerate(documents[:top_k])]

        results = [{"index": rk["index"], "document": documents[rk["index"]], "score": float(rk.get("logit", 0))}
                    for rk in rankings if isinstance(rk.get("index"), int) and 0 <= rk["index"] < len(documents)]
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]

    def close(self):
        if self.client:
            self.client.close()


class MMRReranker:
    def __init__(self, lambda_param: float = 0.5, embedding_client: Optional[EmbeddingClient] = None):
        self.lambda_param = lambda_param
        try:
            self.embedding_client = embedding_client or EmbeddingClient()
        except Exception:
            self.embedding_client = None

    def rerank(self, query: str, documents: list[str], embeddings=None, query_embedding=None, top_k: int = 5) -> list[dict]:
        if not documents:
            return []

        if embeddings is None:
            try:
                embeddings = np.array(self.embedding_client.embed_batch(documents))
            except Exception:
                return [{"index": i, "document": d, "score": 1.0 / (i + 1)} for i, d in enumerate(documents[:top_k])]

        if query_embedding is None:
            try:
                query_embedding = np.array(self.embedding_client.embed(query))
            except Exception:
                query_embedding = embeddings[0]

        def cosine_sim(a, b):
            return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

        relevance = [cosine_sim(query_embedding, e) for e in embeddings]
        selected, sel_embs, remaining = [], [], list(range(len(documents)))

        for _ in range(min(top_k, len(documents))):
            if not remaining:
                break
            best_idx, best_score = remaining[0], float("-inf")
            for idx in remaining:
                max_sim = max((cosine_sim(embeddings[idx], se) for se in sel_embs), default=0.0)
                score = self.lambda_param * relevance[idx] - (1 - self.lambda_param) * max_sim
                if score > best_score:
                    best_idx, best_score = idx, score
            selected.append(best_idx)
            sel_embs.append(embeddings[best_idx])
            remaining.remove(best_idx)

        return [{"index": idx, "document": documents[idx], "score": relevance[idx], "mmr_rank": i + 1}
                for i, idx in enumerate(selected)]


class HybridReranker:
    def __init__(self, use_cross_encoder: bool = True, use_mmr: bool = True, mmr_lambda: float = 0.5):
        self.cross_encoder = CrossEncoderReranker() if use_cross_encoder else None
        try:
            ec = EmbeddingClient()
        except Exception:
            ec = None
        self.mmr = MMRReranker(lambda_param=mmr_lambda, embedding_client=ec) if use_mmr else None

    def rerank(self, query: str, documents: list[str], top_k: int = 5) -> list[dict]:
        if not documents:
            return []

        if self.cross_encoder:
            results = self.cross_encoder.rerank(query, documents, top_k=top_k * 2 if self.mmr else top_k)
        else:
            results = [{"index": i, "document": d, "score": 1.0 / (i + 1)} for i, d in enumerate(documents)]

        if self.mmr and len(results) > 1:
            reranked_docs = [r["document"] for r in results]
            mmr_results = self.mmr.rerank(query, reranked_docs, top_k=top_k)
            return [{"original_index": results[m["index"]].get("index", m["index"]),
                      "document": m["document"], "cross_encoder_score": results[m["index"]]["score"],
                      "mmr_rank": m.get("mmr_rank", i + 1), "relevance_score": m["score"]}
                     for i, m in enumerate(mmr_results)]

        return results[:top_k]
