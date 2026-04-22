"""
Export embeddings in portable NPZ format for XRPLBuilder.

Usage:
    OPENROUTER_API_KEY=xxx python -m src.embeddings.export_embeddings
"""

import json
from datetime import datetime
from pathlib import Path

import numpy as np
from rich.console import Console
from rich.progress import BarColumn, Progress, SpinnerColumn, TextColumn

from .embedder import EmbeddingClient

console = Console()

PROJECT_ROOT = Path(__file__).parent.parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
EMBEDDINGS_DIR = PROJECT_ROOT / "data" / "embeddings"


def export_embeddings(
    input_file: Path | None = None, output_file: Path | None = None,
    batch_size: int = 50, dry_run: bool = False, limit: int | None = None,
) -> Path:
    if input_file is None:
        files = list(PROCESSED_DIR.glob("processed_chunks_*.json"))
        if not files:
            raise FileNotFoundError("No processed chunks file found")
        input_file = max(files, key=lambda p: p.stat().st_mtime)

    with open(input_file, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    if limit:
        chunks = chunks[:limit]

    if dry_run:
        dimensions, model_name = 1024, "dry-run/fake"
    else:
        client = EmbeddingClient()
        dimensions = len(client.embed("test"))
        model_name = client.model

    ids, documents, metadatas = [], [], []
    for c in chunks:
        ids.append(c["id"])
        documents.append(c["content"])
        metadatas.append({k: v for k, v in c.items() if k != "content"})

    all_embeddings = []
    with Progress(SpinnerColumn(), TextColumn("{task.description}"), BarColumn(), TextColumn("{task.completed}/{task.total}"), console=console) as progress:
        task = progress.add_task("Generating embeddings...", total=len(documents))
        for i in range(0, len(documents), batch_size):
            batch = documents[i:i + batch_size]
            try:
                if dry_run:
                    import random
                    embs = [[random.uniform(-1, 1) for _ in range(dimensions)] for _ in batch]
                else:
                    embs = client.embed_batch(batch, batch_size=batch_size)
                all_embeddings.extend(embs)
            except Exception as e:
                console.print(f"[red]Batch failed: {e}[/red]")
                all_embeddings.extend([[0.0] * dimensions for _ in batch])
            progress.advance(task, len(batch))

    if not dry_run:
        client.close()

    EMBEDDINGS_DIR.mkdir(parents=True, exist_ok=True)
    if output_file is None:
        output_file = EMBEDDINGS_DIR / f"embeddings_{datetime.now().strftime('%Y%m%d_%H%M%S')}.npz"

    np.savez_compressed(
        output_file,
        ids=np.array(ids, dtype=object),
        embeddings=np.array(all_embeddings, dtype=np.float32),
        documents=np.array(documents, dtype=object),
        metadatas=np.array([json.dumps(metadatas)], dtype=object),
        model=np.array([model_name], dtype=object),
        dimensions=np.array([dimensions], dtype=np.int32),
        created_at=np.array([datetime.now().isoformat()], dtype=object),
        chunk_count=np.array([len(chunks)], dtype=np.int32),
    )

    console.print(f"[green]Exported {len(chunks)} embeddings to {output_file}[/green]")
    return output_file


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Export embeddings")
    parser.add_argument("--input", type=str)
    parser.add_argument("--output", type=str)
    parser.add_argument("--batch-size", type=int, default=50)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    export_embeddings(
        input_file=Path(args.input) if args.input else None,
        output_file=Path(args.output) if args.output else None,
        batch_size=args.batch_size, dry_run=args.dry_run, limit=args.limit,
    )


if __name__ == "__main__":
    main()
