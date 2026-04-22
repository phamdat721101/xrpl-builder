"""
Main data processor for XRPLBuilder preprocessing pipeline.
"""

import hashlib
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from rich.console import Console
from rich.progress import BarColumn, Progress, SpinnerColumn, TextColumn

from .chunker import CodeChunker, DocumentChunker
from .cleaner import TextCleaner

try:
    from scraper.version_extractor import detect_deprecated_patterns, is_version_current
    HAS_VERSION_EXTRACTOR = True
except ImportError:
    HAS_VERSION_EXTRACTOR = False

try:
    from scraper.config import get_all_config_repo_urls, get_config_repo_info
    HAS_CONFIG = True
except ImportError:
    HAS_CONFIG = False

load_dotenv()

console = Console()

RAW_DATA_DIR = Path(os.getenv("RAW_DATA_DIR", "data/raw"))
PROCESSED_DATA_DIR = Path(os.getenv("PROCESSED_DATA_DIR", "data/processed"))

# Map file extensions to language names
EXT_TO_LANGUAGE = {
    ".rs": "rust", ".c": "c", ".h": "c", ".sol": "solidity",
    ".ts": "typescript", ".js": "javascript", ".py": "python",
    ".toml": "toml", ".json": "json", ".md": "markdown",
}

# Map category to paradigm
CATEGORY_TO_PARADIGM = {
    "wasm": "wasm", "evm": "evm", "hooks": "hooks",
    "native": "native", "bridge": "native", "community": "native",
}


def _detect_paradigm(category: str, extension: str, content: str = "") -> str:
    """Detect XRPL paradigm from category, extension, and content."""
    if category in CATEGORY_TO_PARADIGM:
        return CATEGORY_TO_PARADIGM[category]
    if extension in (".sol",):
        return "evm"
    if extension in (".rs",) and "wasm" in content.lower():
        return "wasm"
    if extension in (".c", ".h") and "hook" in content.lower():
        return "hooks"
    return "native"


class DataProcessor:
    def __init__(
        self,
        doc_max_tokens: int = 512,
        doc_overlap_tokens: int = 50,
        code_max_tokens: int = 1024,
        code_overlap_lines: int = 5,
    ):
        self.text_cleaner = TextCleaner()
        self.doc_chunker = DocumentChunker(max_tokens=doc_max_tokens, overlap_tokens=doc_overlap_tokens)
        self.code_chunker = CodeChunker(max_tokens=code_max_tokens, overlap_lines=code_overlap_lines)

    def _compute_content_hash(self, content: str) -> str:
        return hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]

    def process_scraped_docs(self, input_file: Optional[Path] = None) -> list[dict]:
        if input_file is None:
            input_file = self._find_latest_file("scraped_data_*.json")
        if not input_file or not input_file.exists():
            console.print("[red]No scraped data file found![/red]")
            return []

        with open(input_file, "r", encoding="utf-8") as f:
            raw_data = json.load(f)

        all_chunks = []
        with Progress(SpinnerColumn(), TextColumn("{task.description}"), BarColumn(), TextColumn("{task.completed}/{task.total}"), console=console) as progress:
            task = progress.add_task("Processing documents...", total=len(raw_data))
            for item in raw_data:
                if not item or not item.get("markdown"):
                    progress.advance(task)
                    continue

                content = self.text_cleaner.remove_frontmatter(item["markdown"])
                content = self.text_cleaner.clean(content)
                if not content.strip():
                    progress.advance(task)
                    continue

                category = item.get("category", "")
                metadata = {
                    "source": "documentation",
                    "url": item.get("url", ""),
                    "title": item.get("title") or self.text_cleaner.extract_title(content) or "",
                    "category": category,
                    "subcategory": item.get("subcategory", ""),
                    "paradigm": _detect_paradigm(category, "", content),
                    "scraped_at": item.get("scraped_at", ""),
                    "content_hash": self._compute_content_hash(content),
                }

                for chunk in self.doc_chunker.chunk(content, metadata):
                    all_chunks.append(chunk.to_dict())
                progress.advance(task)

        console.print(f"[green]Processed {len(raw_data)} docs into {len(all_chunks)} chunks[/green]")
        return all_chunks

    def process_github_repos(self, input_file: Optional[Path] = None) -> list[dict]:
        if input_file is None:
            input_file = self._find_latest_file("github_repos_*.json")
        if not input_file or not input_file.exists():
            console.print("[red]No GitHub repos file found![/red]")
            return []

        with open(input_file, "r", encoding="utf-8") as f:
            raw_data = json.load(f)

        config_urls = get_all_config_repo_urls() if HAS_CONFIG else set()
        all_chunks = []

        with Progress(SpinnerColumn(), TextColumn("{task.description}"), BarColumn(), TextColumn("{task.completed}/{task.total}"), console=console) as progress:
            total_files = sum(len(r.get("files", [])) for r in raw_data)
            task = progress.add_task("Processing code files...", total=total_files)

            for repo in raw_data:
                repo_url = repo.get("repo_url", "")
                if config_urls and repo_url not in config_urls:
                    progress.advance(task, len(repo.get("files", [])))
                    continue

                repo_name = repo.get("repo_name", "")
                category = repo.get("category", "")
                subcategory = repo.get("subcategory", "")
                versions = repo.get("versions", {})

                for file_info in repo.get("files", []):
                    content = file_info.get("content", "")
                    extension = file_info.get("extension", "")
                    file_path = file_info.get("path", "")

                    if not content.strip():
                        progress.advance(task)
                        continue

                    language = EXT_TO_LANGUAGE.get(extension, extension.lstrip("."))
                    paradigm = _detect_paradigm(category, extension, content)

                    deprecated_patterns = []
                    if HAS_VERSION_EXTRACTOR and extension in (".rs", ".sol", ".c"):
                        deprecated_patterns = detect_deprecated_patterns(content)

                    metadata = {
                        "source": "github",
                        "repo_name": repo_name,
                        "repo_url": repo_url,
                        "file_path": file_path,
                        "extension": extension,
                        "language": language,
                        "category": category,
                        "subcategory": subcategory,
                        "paradigm": paradigm,
                        "versions": json.dumps(versions) if versions else "",
                        "deprecated_patterns": deprecated_patterns,
                        "content_hash": self._compute_content_hash(content),
                        "scraped_at": datetime.utcnow().isoformat(),
                    }

                    if extension in (".md", ".markdown"):
                        content = self.text_cleaner.remove_frontmatter(content)
                        content = self.text_cleaner.clean(content)
                        chunks = self.doc_chunker.chunk(content, metadata)
                    else:
                        content = self.text_cleaner.clean_code(content, language)
                        chunks = self.code_chunker.chunk(content, extension, metadata)

                    for chunk in chunks:
                        all_chunks.append(chunk.to_dict())
                    progress.advance(task)

        console.print(f"[green]Processed code into {len(all_chunks)} chunks[/green]")
        return all_chunks

    def process_all(self) -> dict:
        PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

        console.print("\n[bold]Step 1: Processing documentation...[/bold]")
        doc_chunks = self.process_scraped_docs()

        console.print("\n[bold]Step 2: Processing code repositories...[/bold]")
        code_chunks = self.process_github_repos()

        all_chunks = doc_chunks + code_chunks

        # Add deterministic IDs
        for chunk in all_chunks:
            hash_input = f"{chunk.get('url', '')}{chunk.get('repo_url', '')}{chunk.get('content', '')[:500]}"
            chunk["id"] = f"chunk_{hashlib.sha256(hash_input.encode()).hexdigest()[:12]}"

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = PROCESSED_DATA_DIR / f"processed_chunks_{timestamp}.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(all_chunks, f, indent=2, ensure_ascii=False)

        console.print(f"\n[green]Saved {len(all_chunks)} chunks to {output_file}[/green]")

        stats = {
            "total_chunks": len(all_chunks),
            "doc_chunks": len(doc_chunks),
            "code_chunks": len(code_chunks),
            "processed_at": datetime.utcnow().isoformat(),
        }
        return stats

    def _find_latest_file(self, pattern: str) -> Optional[Path]:
        files = list(RAW_DATA_DIR.glob(pattern))
        return max(files, key=lambda p: p.stat().st_mtime) if files else None


def process_documents(input_file: Optional[Path] = None) -> list[dict]:
    """Convenience function for processing documents."""
    processor = DataProcessor()
    return processor.process_scraped_docs(input_file)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="XRPLBuilder Data Preprocessing")
    parser.add_argument("--doc-max-tokens", type=int, default=512)
    parser.add_argument("--code-max-tokens", type=int, default=1024)
    args = parser.parse_args()
    processor = DataProcessor(doc_max_tokens=args.doc_max_tokens, code_max_tokens=args.code_max_tokens)
    processor.process_all()


if __name__ == "__main__":
    main()
