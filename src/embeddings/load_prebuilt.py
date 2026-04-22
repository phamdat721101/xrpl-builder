"""
Load pre-built embeddings into ChromaDB for XRPLBuilder.

Usage:
    python -m src.embeddings.load_prebuilt
    python -m src.embeddings.load_prebuilt --input data/embeddings/embeddings_v1.npz
"""

import json
from pathlib import Path
from typing import Optional

import chromadb
import numpy as np
from chromadb.config import Settings
from rich.console import Console
from rich.progress import BarColumn, Progress, SpinnerColumn, TextColumn

console = Console()

PROJECT_ROOT = Path(__file__).parent.parent.parent
EMBEDDINGS_DIR = PROJECT_ROOT / "data" / "embeddings"
CHROMA_DB_DIR = PROJECT_ROOT / "chroma_db"


def load_prebuilt(
    input_file: Optional[Path] = None, collection_name: str = "xrplbuilder",
    reset: bool = False, batch_size: int = 500,
) -> dict:
    if input_file is None:
        files = list(EMBEDDINGS_DIR.glob("embeddings_*.npz"))
        if not files:
            raise FileNotFoundError("No embeddings file found")
        input_file = max(files, key=lambda p: p.stat().st_mtime)

    console.print(f"[blue]Loading: {input_file}[/blue]")
    data = np.load(input_file, allow_pickle=True)

    ids, embeddings, documents = data["ids"], data["embeddings"], data["documents"]
    metadatas = json.loads(data["metadatas"][0])
    chunk_count = int(data["chunk_count"][0])

    CHROMA_DB_DIR.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(CHROMA_DB_DIR), settings=Settings(anonymized_telemetry=False))

    if reset:
        try:
            client.delete_collection(collection_name)
        except Exception:
            pass

    collection = client.get_or_create_collection(name=collection_name, metadata={"hnsw:space": "cosine"})

    def sanitize(meta):
        return {k: (json.dumps(v) if isinstance(v, (list, dict)) else v)
                for k, v in meta.items() if k != "id" and v is not None}

    added = 0
    with Progress(SpinnerColumn(), TextColumn("{task.description}"), BarColumn(), TextColumn("{task.completed}/{task.total}"), console=console) as progress:
        task = progress.add_task("Loading...", total=chunk_count)
        for i in range(0, chunk_count, batch_size):
            end = min(i + batch_size, chunk_count)
            try:
                collection.upsert(
                    ids=[str(x) for x in ids[i:end]],
                    embeddings=embeddings[i:end].tolist(),
                    documents=[str(x) for x in documents[i:end]],
                    metadatas=[sanitize(m) for m in metadatas[i:end]],
                )
                added += end - i
            except Exception as e:
                console.print(f"[red]Batch failed: {e}[/red]")
            progress.advance(task, end - i)

    console.print(f"[green]Loaded {added} items into {collection_name}[/green]")
    return {"collection": collection_name, "added": added, "final_count": collection.count()}


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Load pre-built embeddings")
    parser.add_argument("--input", type=str)
    parser.add_argument("--collection", default="xrplbuilder")
    parser.add_argument("--reset", action="store_true")
    parser.add_argument("--batch-size", type=int, default=500)
    args = parser.parse_args()
    load_prebuilt(
        input_file=Path(args.input) if args.input else None,
        collection_name=args.collection, reset=args.reset, batch_size=args.batch_size,
    )


if __name__ == "__main__":
    main()
