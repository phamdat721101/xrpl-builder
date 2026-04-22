"""
Configuration for XRPLBuilder data scraping.

Thin wrapper around sources.json — the single source of truth for all data sources.
"""

import json
from pathlib import Path

_SOURCES_PATH = Path(__file__).parent.parent / "sources.json"
_DATA = json.loads(_SOURCES_PATH.read_text())
SOURCES = _DATA["sources"]

_SDK_CONFIG = _DATA.get("sdkConfig", {})
WASM_STDLIB_VERSION = _SDK_CONFIG.get("wasmStdlibVersion", "latest")
XRPL_JS_VERSION = _SDK_CONFIG.get("xrplJsVersion", "latest")
SOLIDITY_VERSION = _SDK_CONFIG.get("solidityVersion", "0.8.24")
MIN_HOOKS_VERSION = _SDK_CONFIG.get("minHooksVersion", "v3")

CATEGORIES = ["wasm", "evm", "native", "hooks", "bridge", "community"]


def get_all_config_repo_urls() -> set[str]:
    return {s["url"] for s in SOURCES if s["type"] == "github"}


def get_config_repo_info() -> dict[str, dict]:
    info = {}
    for s in SOURCES:
        if s["type"] != "github":
            continue
        info[s["url"]] = {
            "category": s["category"],
            "subcategory": s["subcategory"],
        }
    return info


def get_sources_by_milestone(milestone: str) -> list[dict]:
    return [s for s in SOURCES if s["milestone"] == milestone]


def get_sources_by_type(source_type: str) -> list[dict]:
    return [s for s in SOURCES if s["type"] == source_type]


def get_sources_by_category(category: str) -> list[dict]:
    return [s for s in SOURCES if s["category"] == category]


def _build_docs_dict(category: str) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {}
    for s in SOURCES:
        if s["type"] == "documentation" and s["category"] == category:
            result.setdefault(s["subcategory"], []).append(s["url"])
    return result


def _build_project_urls_dict(category: str) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {}
    for s in SOURCES:
        if s["type"] == "github" and s["category"] == category:
            result.setdefault(s["subcategory"], []).append(s["url"])
    return result


DOCS = {cat: _build_docs_dict(cat) for cat in CATEGORIES}
REPOS = {cat: _build_project_urls_dict(cat) for cat in CATEGORIES}

ALL_SOURCES = {
    cat: {**_build_docs_dict(cat), **_build_project_urls_dict(cat)} for cat in CATEGORIES
}
