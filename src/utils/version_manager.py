"""XRPL SDK Version Manager — reads shared/xrpl-versions.json."""

import json
from functools import lru_cache
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent
SHARED_CONFIG_PATH = PROJECT_ROOT / "shared" / "xrpl-versions.json"


@lru_cache(maxsize=1)
def load_version_config() -> dict:
    if not SHARED_CONFIG_PATH.exists():
        return {"wasmStdlib": {"latest": "0.1"}, "xrplJs": {"latest": "3.1.0"}, "solidity": {"latest": "0.8.24"}}
    with open(SHARED_CONFIG_PATH, "r") as f:
        return json.load(f)


def get_wasm_stdlib_version() -> str:
    return load_version_config().get("wasmStdlib", {}).get("latest", "0.1")


def get_xrpl_js_version() -> str:
    return load_version_config().get("xrplJs", {}).get("latest", "3.1.0")


def get_solidity_version() -> str:
    return load_version_config().get("solidity", {}).get("latest", "0.8.24")


def compare_versions(a: str, b: str) -> int:
    """Compare two semver strings. Returns -1, 0, or 1."""
    def parts(v):
        return [int(x) for x in v.replace("v", "").split(".")[:3]] + [0, 0, 0]
    pa, pb = parts(a)[:3], parts(b)[:3]
    return (pa > pb) - (pa < pb)
