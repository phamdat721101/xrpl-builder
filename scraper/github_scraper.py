"""
GitHub Repository Scraper for XRPLBuilder.
Clones repositories and extracts code files for the RAG pipeline.
Targets XRPLF, ripple, XRPL-Labs, xrplevm orgs.
"""

import asyncio
import json
import logging
import os
import shutil
import subprocess
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from .config import REPOS, get_all_config_repo_urls, get_config_repo_info

load_dotenv()

console = Console()
logger = logging.getLogger(__name__)

MAX_RETRIES = 3
RETRY_DELAY_BASE = 5

RAW_DATA_DIR = Path(os.getenv("RAW_DATA_DIR", "data/raw"))
REPOS_DIR = RAW_DATA_DIR / "repos"

CODE_EXTENSIONS = {
    ".rs", ".c", ".h", ".toml", ".md", ".json",
    ".ts", ".js", ".sol", ".py",
}

SKIP_DIRS = {
    "node_modules", "target", ".git", "dist", "build",
    "__pycache__", ".cargo", "vendor", "third_party",
    "artifacts", ".next", "coverage",
}

SKIP_FILE_NAMES = {"package-lock.json", "yarn.lock", "Cargo.lock", "pnpm-lock.yaml"}


def clone_repo(repo_url: str, target_dir: Path, retries: int = MAX_RETRIES, force_reclone: bool = False) -> bool:
    if target_dir.exists():
        if force_reclone:
            shutil.rmtree(target_dir, ignore_errors=True)
        else:
            return True

    target_dir.parent.mkdir(parents=True, exist_ok=True)

    for attempt in range(retries):
        try:
            result = subprocess.run(
                ["git", "clone", "--depth", "1", repo_url, str(target_dir)],
                capture_output=True, text=True, timeout=300,
            )
            if result.returncode == 0:
                return True

            retryable = ["connection", "timeout", "could not resolve", "unable to access", "rate limit"]
            if any(e in result.stderr.lower() for e in retryable) and attempt < retries - 1:
                time.sleep(RETRY_DELAY_BASE * (2 ** attempt))
                if target_dir.exists():
                    shutil.rmtree(target_dir, ignore_errors=True)
                continue
            logger.error(f"Failed to clone {repo_url}: {result.stderr}")
            return False
        except subprocess.TimeoutExpired:
            if attempt < retries - 1:
                time.sleep(RETRY_DELAY_BASE * (2 ** attempt))
                if target_dir.exists():
                    shutil.rmtree(target_dir, ignore_errors=True)
                continue
            return False
        except Exception as e:
            if attempt < retries - 1:
                time.sleep(RETRY_DELAY_BASE * (2 ** attempt))
                if target_dir.exists():
                    shutil.rmtree(target_dir, ignore_errors=True)
                continue
            logger.error(f"Error cloning {repo_url}: {e}")
            return False
    return False


def extract_code_files(repo_dir: Path) -> list[dict]:
    files = []
    try:
        all_files = list(repo_dir.rglob("*"))
    except Exception:
        return files

    for path in all_files:
        try:
            if not path.is_file():
                continue
            if any(skip in path.parts for skip in SKIP_DIRS):
                continue
            if path.suffix not in CODE_EXTENSIONS:
                continue
            if path.name in SKIP_FILE_NAMES:
                continue

            content = path.read_text(encoding="utf-8", errors="ignore")
            if len(content) > 100_000 or not content.strip():
                continue

            files.append({
                "path": str(path.relative_to(repo_dir)),
                "extension": path.suffix,
                "content": content,
                "lines": len(content.splitlines()),
            })
        except Exception:
            continue
    return files


def extract_version_from_repo(repo_dir: Path) -> dict:
    """Extract XRPL-specific versions from repo files."""
    versions = {}

    # Cargo.toml → xrpl-wasm-stdlib version
    for cargo in repo_dir.rglob("Cargo.toml"):
        if "target" in cargo.parts:
            continue
        try:
            import toml
            data = toml.load(cargo)
            deps = data.get("dependencies", {})
            for dep_name in ["xrpl-wasm-stdlib", "xrpl_wasm_stdlib"]:
                dep = deps.get(dep_name)
                if dep:
                    versions["wasm_stdlib"] = dep if isinstance(dep, str) else dep.get("version", "")
                    break
        except Exception:
            pass

    # package.json → xrpl.js version
    pkg = repo_dir / "package.json"
    if pkg.exists():
        try:
            data = json.loads(pkg.read_text())
            for deps_key in ["dependencies", "devDependencies"]:
                xrpl_ver = data.get(deps_key, {}).get("xrpl")
                if xrpl_ver:
                    versions["xrpl_js"] = xrpl_ver
                    break
        except Exception:
            pass

    # Solidity pragma
    for sol in repo_dir.rglob("*.sol"):
        if "node_modules" in sol.parts:
            continue
        try:
            import re
            content = sol.read_text(encoding="utf-8", errors="ignore")
            m = re.search(r"pragma\s+solidity\s+([^;]+);", content)
            if m:
                versions["solidity"] = m.group(1).strip()
                break
        except Exception:
            pass

    return versions


def get_repo_name(url: str) -> str:
    parts = url.rstrip("/").split("/")
    return f"{parts[-2]}_{parts[-1]}" if len(parts) >= 2 else parts[-1]


async def scrape_all_repos(
    categories: Optional[list[str]] = None, force_reclone: bool = False,
) -> None:
    REPOS_DIR.mkdir(parents=True, exist_ok=True)

    all_repos = []
    for category, subcategories in REPOS.items():
        if categories and category not in categories:
            continue
        for subcategory, urls in subcategories.items():
            for url in urls:
                if "github.com" in url:
                    all_repos.append({"url": url, "category": category, "subcategory": subcategory})

    results = []

    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
        task = progress.add_task("Processing repositories...", total=len(all_repos))

        for repo_info in all_repos:
            url = repo_info["url"]
            repo_name = get_repo_name(url)
            target_dir = REPOS_DIR / repo_name

            progress.update(task, description=f"Processing {repo_name}...")

            if clone_repo(url, target_dir, force_reclone=force_reclone):
                files = extract_code_files(target_dir)
                versions = extract_version_from_repo(target_dir)

                results.append({
                    "repo_url": url,
                    "repo_name": repo_name,
                    "category": repo_info["category"],
                    "subcategory": repo_info["subcategory"],
                    "versions": versions,
                    "files": files,
                    "file_count": len(files),
                    "scraped_at": datetime.utcnow().isoformat(),
                })
            progress.advance(task)

    output_file = RAW_DATA_DIR / f"github_repos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    total_files = sum(r["file_count"] for r in results)
    console.print(f"\n[green]Processed {len(results)} repos with {total_files} files. Saved to {output_file}[/green]")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="XRPLBuilder GitHub Scraper")
    parser.add_argument("--categories", nargs="+", choices=["wasm", "evm", "native", "hooks", "bridge", "community"])
    parser.add_argument("--force-reclone", action="store_true")
    parser.add_argument("--clean", action="store_true")
    args = parser.parse_args()

    if args.clean and REPOS_DIR.exists():
        shutil.rmtree(REPOS_DIR)

    asyncio.run(scrape_all_repos(categories=args.categories, force_reclone=args.force_reclone))


if __name__ == "__main__":
    main()
