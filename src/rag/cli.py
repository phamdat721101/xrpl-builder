"""
RAG CLI for XRPLBuilder — manage RAG sources.

Usage:
    python -m src.rag.cli add <url> --category <cat>
    python -m src.rag.cli list
    python -m src.rag.cli status
    python -m src.rag.cli sync
    python -m src.rag.cli remove <url>
"""

import argparse
import asyncio
import os
import sys
from pathlib import Path

from rich.console import Console
from rich.table import Table

from .registry import SourceRegistry, Source, SourceType, SourceStatus

console = Console()
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


def cmd_add(args):
    registry = SourceRegistry()
    source = registry.add_source(
        url=args.url, category=args.category,
        subcategory=args.subcategory or "",
        source_type=SourceType(args.type) if args.type else None,
    )
    console.print(f"[green]Added: {source.url} ({source.source_type.value}, {source.category})[/green]")


def cmd_remove(args):
    registry = SourceRegistry()
    source = registry.remove_source(args.url)
    if source:
        console.print(f"[green]Removed: {source.url}[/green]")
    else:
        console.print(f"[red]Not found: {args.url}[/red]")


def cmd_list(args):
    registry = SourceRegistry()
    sources = registry.list_sources(
        category=args.category,
        source_type=SourceType(args.type) if args.type else None,
        status=SourceStatus(args.status) if args.status else None,
    )
    if not sources:
        console.print("[yellow]No sources found[/yellow]")
        return

    table = Table(title=f"RAG Sources ({len(sources)})")
    table.add_column("ID", style="dim")
    table.add_column("Type")
    table.add_column("Category")
    table.add_column("Status")
    table.add_column("Chunks", justify="right")
    table.add_column("URL", overflow="fold")

    for s in sources:
        color = {"active": "green", "pending": "yellow", "error": "red"}.get(s.status.value, "dim")
        table.add_row(s.id[:8], s.source_type.value[:4], s.category,
                       f"[{color}]{s.status.value}[/{color}]", str(s.chunk_count),
                       s.url[:60] + ("..." if len(s.url) > 60 else ""))
    console.print(table)


def cmd_status(args):
    stats = SourceRegistry().get_statistics()
    console.print(f"\n[bold]XRPLBuilder RAG Status[/bold]")
    console.print(f"  Sources: {stats['total_sources']}, Chunks: {stats['total_chunks']}")
    console.print(f"  Last sync: {stats['last_sync'] or 'Never'}")
    for cat, count in sorted(stats.get("by_category", {}).items()):
        console.print(f"  {cat}: {count}")


def cmd_sync(args):
    registry = SourceRegistry()
    sources = registry.get_sources_needing_update()
    if args.category:
        sources = [s for s in sources if s.category == args.category]
    if not sources:
        console.print("[green]All sources up to date![/green]")
        return
    console.print(f"[bold]Found {len(sources)} sources to process[/bold]")
    # Processing would happen here with scraper + processor + embedder
    registry.mark_sync_complete()


def cmd_import(args):
    from scraper.config import ALL_SOURCES
    registry = SourceRegistry()
    added = registry.import_from_config(ALL_SOURCES)
    console.print(f"[green]Imported {added} new sources[/green]")


def main():
    parser = argparse.ArgumentParser(prog="rag", description="XRPLBuilder RAG CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("add")
    p.add_argument("url")
    p.add_argument("--category", "-c", required=True)
    p.add_argument("--subcategory", "-s")
    p.add_argument("--type", "-t", choices=["documentation", "github"])

    p = sub.add_parser("remove")
    p.add_argument("url")

    p = sub.add_parser("list")
    p.add_argument("--category", "-c")
    p.add_argument("--type", "-t", choices=["documentation", "github"])
    p.add_argument("--status", choices=["active", "pending", "error", "removed"])

    sub.add_parser("status")

    p = sub.add_parser("sync")
    p.add_argument("--category", "-c")

    sub.add_parser("import")

    args = parser.parse_args()
    {"add": cmd_add, "remove": cmd_remove, "list": cmd_list,
     "status": cmd_status, "sync": cmd_sync, "import": cmd_import}[args.command](args)


if __name__ == "__main__":
    main()
