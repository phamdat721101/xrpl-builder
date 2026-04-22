"""
XRPLBuilder Documentation Scraper using crawl4ai.
Scrapes XRPL docs, EVM docs, Hooks docs, and related resources.
"""

import asyncio
import json
import logging
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Optional
from urllib.parse import urljoin

from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode
from dotenv import load_dotenv
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from .config import ALL_SOURCES

load_dotenv()

console = Console()
logger = logging.getLogger(__name__)

MAX_RETRIES = 3
RETRY_DELAY_BASE = 2

RAW_DATA_DIR = Path(os.getenv("RAW_DATA_DIR", "data/raw"))

# Site-specific CSS selectors for content extraction
SITE_SELECTORS = {
    "docs.xrplevm.org": ".vp-doc",          # VitePress
    "xrpl-hooks.readme.io": ".content-body", # ReadMe.io
    "hooks.xrpl.org": ".markdown-body",      # GitHub-style
    "xrpl.org": "main",                      # XRPL.org
}


def sanitize_filename(url: str) -> str:
    name = re.sub(r"https?://", "", url)
    name = re.sub(r"[/\\?%*:|\"<>.]", "_", name)
    return name[:100]


def _get_site_config(url: str) -> CrawlerRunConfig:
    """Return CrawlerRunConfig with site-specific extraction rules."""
    css_selector = None
    for domain, selector in SITE_SELECTORS.items():
        if domain in url:
            css_selector = selector
            break

    return CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        word_count_threshold=10,
        exclude_external_links=True,
        process_iframes=False,
        css_selector=css_selector,
    )


async def scrape_url(
    crawler: AsyncWebCrawler, url: str, category: str, subcategory: str,
    retries: int = MAX_RETRIES,
) -> Optional[dict]:
    for attempt in range(retries):
        try:
            config = _get_site_config(url)
            result = await crawler.arun(url=url, config=config)

            if result.success:
                return {
                    "url": url,
                    "category": category,
                    "subcategory": subcategory,
                    "title": result.metadata.get("title", "") if result.metadata else "",
                    "description": result.metadata.get("description", "") if result.metadata else "",
                    "markdown": result.markdown or "",
                    "links": result.links or {},
                    "scraped_at": datetime.utcnow().isoformat(),
                }

            error_msg = getattr(result, 'error_message', "Unknown error")
            retryable = ["timeout", "navigation", "context was destroyed", "connection"]
            if any(e in str(error_msg).lower() for e in retryable) and attempt < retries - 1:
                await asyncio.sleep(RETRY_DELAY_BASE * (2 ** attempt))
                continue
            logger.error(f"Failed to scrape {url}: {error_msg}")
            return None

        except Exception as e:
            if attempt < retries - 1:
                await asyncio.sleep(RETRY_DELAY_BASE * (2 ** attempt))
                continue
            logger.error(f"Error scraping {url}: {e}")
            return None
    return None


async def scrape_github_repo(
    crawler: AsyncWebCrawler, repo_url: str, category: str, subcategory: str,
) -> list[dict]:
    results = []
    main_result = await scrape_url(crawler, repo_url, category, subcategory)
    if main_result:
        results.append(main_result)

    for branch in ["main", "master"]:
        readme_url = f"{repo_url}/blob/{branch}/README.md"
        r = await scrape_url(crawler, readme_url, category, f"{subcategory}_readme")
        if r and r.get("markdown"):
            results.append(r)
            break
    return results


async def scrape_documentation_site(
    crawler: AsyncWebCrawler, base_url: str, category: str, subcategory: str,
    max_pages: int = 50,
) -> list[dict]:
    results, visited, to_visit = [], set(), [base_url]

    while to_visit and len(visited) < max_pages:
        url = to_visit.pop(0)
        if url in visited:
            continue
        visited.add(url)
        result = await scrape_url(crawler, url, category, subcategory)
        if result:
            results.append(result)
            for link in (result.get("links") or {}).get("internal", []):
                href = link.get("href", "")
                if href.startswith("/"):
                    href = urljoin(base_url, href)
                if href.startswith(base_url) and href not in visited:
                    to_visit.append(href)
    return results


async def run_scraper(categories: Optional[list[str]] = None, max_concurrent: int = 3) -> None:
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    browser_config = BrowserConfig(headless=True, verbose=False)
    all_results = []

    async with AsyncWebCrawler(config=browser_config) as crawler:
        sources = ALL_SOURCES if categories is None else {
            k: v for k, v in ALL_SOURCES.items() if k in categories
        }

        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
            for category, subcategories in sources.items():
                task = progress.add_task(f"Scraping {category}...", total=None)
                for subcategory, urls in subcategories.items():
                    for url in urls:
                        progress.update(task, description=f"Scraping {category}/{subcategory}: {url[:50]}...")
                        if "github.com" in url:
                            results = await scrape_github_repo(crawler, url, category, subcategory)
                        elif any(d in url for d in ["docs.", "/docs/"]):
                            results = await scrape_documentation_site(crawler, url, category, subcategory, max_pages=30)
                        else:
                            r = await scrape_url(crawler, url, category, subcategory)
                            results = [r] if r else []
                        all_results.extend(results)
                        await asyncio.sleep(1)
                progress.remove_task(task)

    output_file = RAW_DATA_DIR / f"scraped_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)

    console.print(f"\n[green]Scraped {len(all_results)} pages. Saved to {output_file}[/green]")

    markdown_dir = RAW_DATA_DIR / "markdown"
    markdown_dir.mkdir(exist_ok=True)
    for result in all_results:
        if result and result.get("markdown"):
            filename = sanitize_filename(result["url"]) + ".md"
            content = f"---\nurl: {result['url']}\ntitle: {result.get('title', '')}\ncategory: {result['category']}\nsubcategory: {result['subcategory']}\nscraped_at: {result['scraped_at']}\n---\n\n{result['markdown']}\n"
            (markdown_dir / filename).write_text(content, encoding="utf-8")

    console.print(f"[green]Saved {len(all_results)} markdown files to {markdown_dir}[/green]")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="XRPLBuilder Documentation Scraper")
    parser.add_argument("--categories", nargs="+", choices=list(ALL_SOURCES.keys()), help="Categories to scrape")
    parser.add_argument("--max-concurrent", type=int, default=3)
    args = parser.parse_args()
    asyncio.run(run_scraper(categories=args.categories, max_concurrent=args.max_concurrent))


if __name__ == "__main__":
    main()
