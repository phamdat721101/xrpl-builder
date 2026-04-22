"""
ChromaDB vector database for XRPLBuilder.
Collection: 'xrplbuilder'. Metadata: paradigm, language.
"""

import json
import logging
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from threading import Lock
from typing import Optional

import chromadb
from chromadb.config import Settings
from dotenv import load_dotenv
from rich.console import Console
from rich.progress import BarColumn, Progress, SpinnerColumn, TextColumn

from .embedder import EmbeddingAPIError, EmbeddingClient

load_dotenv()

logger = logging.getLogger(__name__)
console = Console()

_PROJECT_ROOT = Path(__file__).parent.parent.parent
PROCESSED_DATA_DIR = Path(os.getenv("PROCESSED_DATA_DIR", _PROJECT_ROOT / "data" / "processed"))
CHROMA_DB_DIR = _PROJECT_ROOT / "chroma_db"

# XRPL category boosts
DEFAULT_CATEGORY_BOOSTS = {
    "wasm": 1.3,
    "evm": 1.2,
    "native": 1.2,
    "hooks": 1.1,
    "bridge": 1.0,
    "community": 0.9,
}


class VectorDB:
    def __init__(
        self,
        collection_name: str = "xrplbuilder",
        persist_directory: Optional[Path] = None,
        embedding_client: Optional[EmbeddingClient] = None,
    ):
        self.collection_name = collection_name
        self.persist_directory = (persist_directory or CHROMA_DB_DIR).resolve()
        self.persist_directory.mkdir(parents=True, exist_ok=True)

        self.client = chromadb.PersistentClient(
            path=str(self.persist_directory),
            settings=Settings(anonymized_telemetry=False),
        )

        if embedding_client is not None:
            self.embedding_client = embedding_client
        else:
            try:
                self.embedding_client = EmbeddingClient()
            except (ValueError, Exception) as e:
                logger.warning(f"EmbeddingClient unavailable: {e}")
                self.embedding_client = None

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def ingest_chunks(self, chunks: list[dict], batch_size: int = 50, max_workers: int = 2) -> int:
        # Deduplicate by ID
        seen, deduped = set(), []
        for c in chunks:
            cid = c.get("id", "")
            if cid not in seen:
                seen.add(cid)
                deduped.append(c)

        total_ingested, lock = 0, Lock()
        batches = [deduped[i:i + batch_size] for i in range(0, len(deduped), batch_size)]

        def sanitize(chunk):
            result = {}
            for k, v in chunk.items():
                if k in ("id", "content"):
                    continue
                if v is None:
                    continue
                if isinstance(v, list):
                    result[k] = json.dumps(v) if v else "[]"
                elif isinstance(v, dict):
                    result[k] = json.dumps(v)
                elif isinstance(v, (str, int, float, bool)):
                    result[k] = v
                else:
                    result[k] = str(v)
            return result

        with Progress(SpinnerColumn(), TextColumn("{task.description}"), BarColumn(), TextColumn("{task.completed}/{task.total}"), console=console) as progress:
            task = progress.add_task("Ingesting chunks...", total=len(deduped))

            def process_batch(batch, batch_num):
                ids = [c["id"] for c in batch]
                docs = [c["content"] for c in batch]
                metas = [sanitize(c) for c in batch]
                try:
                    embeddings = self.embedding_client.embed_batch(docs)
                    with lock:
                        self.collection.upsert(ids=ids, embeddings=embeddings, documents=docs, metadatas=metas)
                    return len(batch), None
                except Exception as e:
                    return 0, str(e)

            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                futures = {executor.submit(process_batch, b, i): i for i, b in enumerate(batches)}
                for future in as_completed(futures):
                    ingested, error = future.result()
                    if error:
                        console.print(f"[red]Batch error: {error}[/red]")
                    total_ingested += ingested
                    progress.advance(task, ingested or batch_size)

        return total_ingested

    def query(self, query_text: str, n_results: int = 10, where: Optional[dict] = None) -> dict:
        if self.embedding_client is None:
            raise RuntimeError("EmbeddingClient not available")
        qe = self.embedding_client.embed(query_text)
        return self.collection.query(
            query_embeddings=[qe], n_results=n_results, where=where,
            include=["documents", "metadatas", "distances"],
        )

    def hybrid_search(
        self, query_text: str, n_results: int = 10, where: Optional[dict] = None,
        alpha: float = 0.5, category_boosts: Optional[dict] = None,
    ) -> dict:
        vector_results = self.query(query_text, n_results=n_results * 3, where=where)
        if not vector_results["ids"] or not vector_results["ids"][0]:
            return {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}

        docs = vector_results["documents"][0]
        metas = vector_results["metadatas"][0]
        dists = vector_results["distances"][0]

        # Vector scores
        v_scores = [max(0.0, 1.0 - d / 2.0) for d in dists]

        # BM25 scores
        try:
            from rank_bm25 import BM25Okapi
            tokenized = [d.lower().split() for d in docs]
            bm25 = BM25Okapi(tokenized)
            bm25_raw = bm25.get_scores(query_text.lower().split())
            mx = max(bm25_raw) if max(bm25_raw) > 0 else 1.0
            bm25_norm = [s / mx for s in bm25_raw]
        except ImportError:
            bm25_norm = [0.0] * len(docs)

        boosts = category_boosts or DEFAULT_CATEGORY_BOOSTS
        combined = []
        for i in range(len(docs)):
            score = alpha * bm25_norm[i] + (1 - alpha) * v_scores[i]
            cat = metas[i].get("category", "")
            score *= boosts.get(cat, 1.0)
            combined.append((i, score))

        combined.sort(key=lambda x: x[1], reverse=True)
        top = combined[:n_results]

        return {
            "ids": [[vector_results["ids"][0][i] for i, _ in top]],
            "documents": [[docs[i] for i, _ in top]],
            "metadatas": [[metas[i] for i, _ in top]],
            "distances": [[dists[i] for i, _ in top]],
            "scores": [[s for _, s in top]],
        }

    def get_stats(self) -> dict:
        return {
            "collection_name": self.collection_name,
            "count": self.collection.count(),
            "persist_directory": str(self.persist_directory),
        }

    def delete_by_ids(self, ids: list[str]) -> int:
        if not ids:
            return 0
        try:
            self.collection.delete(ids=ids)
            return len(ids)
        except Exception:
            return 0

    def delete_collection(self):
        self.client.delete_collection(self.collection_name)


def ingest_from_file(input_file: Optional[Path] = None, collection_name: str = "xrplbuilder", batch_size: int = 50) -> dict:
    if input_file is None:
        files = list(PROCESSED_DATA_DIR.glob("processed_chunks_*.json"))
        if not files:
            console.print("[red]No processed chunks file found![/red]")
            return {}
        input_file = max(files, key=lambda p: p.stat().st_mtime)

    with open(input_file, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    db = VectorDB(collection_name=collection_name)
    ingested = db.ingest_chunks(chunks, batch_size=batch_size)
    stats = db.get_stats()
    stats["ingested"] = ingested
    return stats


def main():
    import argparse
    parser = argparse.ArgumentParser(description="XRPLBuilder Vector DB Ingestion")
    parser.add_argument("--collection", default="xrplbuilder")
    parser.add_argument("--batch-size", type=int, default=50)
    parser.add_argument("--reset", action="store_true")
    args = parser.parse_args()
    if args.reset:
        VectorDB(collection_name=args.collection).delete_collection()
    ingest_from_file(collection_name=args.collection, batch_size=args.batch_size)


if __name__ == "__main__":
    main()
