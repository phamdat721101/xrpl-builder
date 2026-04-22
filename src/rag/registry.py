"""
Source Registry for XRPLBuilder RAG Pipeline.
"""

import json
import hashlib
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Optional
from enum import Enum


class SourceType(str, Enum):
    DOCUMENTATION = "documentation"
    GITHUB = "github"


class SourceStatus(str, Enum):
    ACTIVE = "active"
    PENDING = "pending"
    ERROR = "error"
    REMOVED = "removed"


@dataclass
class Source:
    url: str
    source_type: SourceType
    category: str
    subcategory: str = ""
    paradigm: str = ""  # wasm, evm, hooks, native
    status: SourceStatus = SourceStatus.PENDING
    last_modified: Optional[str] = None
    etag: Optional[str] = None
    commit_hash: Optional[str] = None
    content_hash: Optional[str] = None
    last_scraped: Optional[str] = None
    last_processed: Optional[str] = None
    chunk_ids: list[str] = field(default_factory=list)
    chunk_count: int = 0
    last_error: Optional[str] = None
    error_count: int = 0

    @property
    def id(self) -> str:
        return hashlib.sha256(self.url.encode()).hexdigest()[:16]

    def to_dict(self) -> dict:
        data = asdict(self)
        data["source_type"] = self.source_type.value
        data["status"] = self.status.value
        data["id"] = self.id
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "Source":
        if "source_type" in data:
            data["source_type"] = SourceType(data["source_type"])
        if "status" in data:
            data["status"] = SourceStatus(data["status"])
        data.pop("id", None)
        return cls(**data)


class SourceRegistry:
    STATE_DIR = Path(".rag-state")
    REGISTRY_FILE = STATE_DIR / "sources.json"

    def __init__(self, state_dir: Optional[Path] = None):
        if state_dir:
            self.STATE_DIR = state_dir
            self.REGISTRY_FILE = state_dir / "sources.json"
        self._sources: Optional[dict[str, Source]] = None
        self._meta: dict = {}

    def _load(self):
        if self._sources is not None:
            return
        if not self.REGISTRY_FILE.exists():
            self._sources = {}
            self._meta = {}
            return
        try:
            data = json.loads(self.REGISTRY_FILE.read_text())
            self._sources = {k: Source.from_dict(v) for k, v in data.get("sources", {}).items()}
            self._meta = {k: v for k, v in data.items() if k != "sources"}
        except Exception:
            self._sources = {}
            self._meta = {}

    def save(self):
        self.STATE_DIR.mkdir(parents=True, exist_ok=True)
        self._load()
        data = {**self._meta, "sources": {k: v.to_dict() for k, v in self._sources.items()}}
        self.REGISTRY_FILE.write_text(json.dumps(data, indent=2))

    def add_source(self, url: str, category: str, subcategory: str = "", source_type: Optional[SourceType] = None) -> Source:
        self._load()
        if source_type is None:
            source_type = SourceType.GITHUB if "github.com" in url else SourceType.DOCUMENTATION
        source = Source(url=url, source_type=source_type, category=category, subcategory=subcategory)
        if source.id in self._sources:
            return self._sources[source.id]
        self._sources[source.id] = source
        self.save()
        return source

    def get_source(self, url_or_id: str) -> Optional[Source]:
        self._load()
        if url_or_id in self._sources:
            return self._sources[url_or_id]
        sid = hashlib.sha256(url_or_id.encode()).hexdigest()[:16]
        return self._sources.get(sid)

    def remove_source(self, url_or_id: str) -> Optional[Source]:
        source = self.get_source(url_or_id)
        if source:
            del self._sources[source.id]
            self.save()
        return source

    def update_source_state(self, url_or_id: str, **kwargs) -> Optional[Source]:
        source = self.get_source(url_or_id)
        if not source:
            return None
        for k, v in kwargs.items():
            if v is not None and hasattr(source, k):
                setattr(source, k, v)
        if "chunk_ids" in kwargs and kwargs["chunk_ids"] is not None:
            source.chunk_count = len(kwargs["chunk_ids"])
        self.save()
        return source

    def list_sources(self, category: Optional[str] = None, source_type: Optional[SourceType] = None, status: Optional[SourceStatus] = None) -> list[Source]:
        self._load()
        sources = list(self._sources.values())
        if category:
            sources = [s for s in sources if s.category == category]
        if source_type:
            sources = [s for s in sources if s.source_type == source_type]
        if status:
            sources = [s for s in sources if s.status == status]
        return sources

    def get_sources_needing_update(self) -> list[Source]:
        self._load()
        return [s for s in self._sources.values() if s.status in (SourceStatus.PENDING, SourceStatus.ERROR, SourceStatus.ACTIVE)]

    def import_from_config(self, config: dict) -> int:
        added = 0
        for category, subcats in config.items():
            for subcat, urls in subcats.items():
                for url in urls:
                    s = self.add_source(url=url, category=category, subcategory=subcat)
                    if s.status == SourceStatus.PENDING:
                        added += 1
        return added

    def get_statistics(self) -> dict:
        self._load()
        by_cat, by_status = {}, {}
        for s in self._sources.values():
            by_cat[s.category] = by_cat.get(s.category, 0) + 1
            by_status[s.status.value] = by_status.get(s.status.value, 0) + 1
        return {
            "total_sources": len(self._sources),
            "total_chunks": sum(s.chunk_count for s in self._sources.values()),
            "last_sync": self._meta.get("last_sync"),
            "last_full_rebuild": self._meta.get("last_full_rebuild"),
            "by_category": by_cat,
            "by_status": by_status,
        }

    def mark_sync_complete(self):
        self._meta["last_sync"] = datetime.now().isoformat()
        self.save()

    def mark_rebuild_complete(self):
        now = datetime.now().isoformat()
        self._meta["last_full_rebuild"] = now
        self._meta["last_sync"] = now
        self.save()
