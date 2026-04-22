"""
Version Extractor for XRPLBuilder.
Extracts SDK versions for xrpl-wasm-stdlib, xrpl.js, Solidity compiler, and Hooks.
"""

import json
import re
from pathlib import Path
from typing import Optional

import httpx
from rich.console import Console

console = Console()

# XRPL-specific deprecated patterns
DEPRECATED_PATTERNS = [
    (r"pragma\s+solidity\s+0\.[0-7]\.", "Solidity < 0.8 is deprecated for XRPL EVM"),
    (r'xrpl-wasm-stdlib\s*=\s*"0\.0\.', "xrpl-wasm-stdlib 0.0.x is pre-release"),
]

CURRENT_PATTERNS = [
    "xrpl_wasm_stdlib",
    "pragma solidity ^0.8",
    "hooks_api.h",
]


def get_latest_xrpl_js_version() -> Optional[str]:
    """Fetch latest xrpl.js version from npm."""
    try:
        with httpx.Client() as client:
            r = client.get("https://registry.npmjs.org/xrpl/latest", timeout=10.0)
            r.raise_for_status()
            return r.json().get("version")
    except Exception as e:
        console.print(f"[red]Error fetching xrpl.js version: {e}[/red]")
        return None


def get_latest_wasm_stdlib_version() -> Optional[str]:
    """Fetch latest xrpl-wasm-stdlib version from crates.io."""
    try:
        with httpx.Client() as client:
            r = client.get(
                "https://crates.io/api/v1/crates/xrpl-wasm-stdlib",
                headers={"User-Agent": "XRPLBuilder/1.0"},
                timeout=10.0,
            )
            r.raise_for_status()
            return r.json()["crate"]["max_stable_version"]
    except Exception:
        return None


def extract_wasm_version_from_cargo(cargo_path: Path) -> Optional[str]:
    try:
        import toml
        data = toml.load(cargo_path)
        deps = data.get("dependencies", {})
        for name in ["xrpl-wasm-stdlib", "xrpl_wasm_stdlib"]:
            dep = deps.get(name)
            if dep is None:
                continue
            if isinstance(dep, str):
                return dep.strip("\"'")
            if isinstance(dep, dict):
                return dep.get("version", "").strip("\"'") or None
    except Exception:
        pass
    return None


def extract_solidity_version(content: str) -> Optional[str]:
    m = re.search(r"pragma\s+solidity\s+([^;]+);", content)
    return m.group(1).strip() if m else None


def extract_xrpl_js_version(package_json_path: Path) -> Optional[str]:
    try:
        data = json.loads(package_json_path.read_text())
        for key in ["dependencies", "devDependencies"]:
            ver = data.get(key, {}).get("xrpl")
            if ver:
                return ver
    except Exception:
        pass
    return None


def detect_deprecated_patterns(content: str) -> list[str]:
    return [msg for pattern, msg in DEPRECATED_PATTERNS if re.search(pattern, content)]


def compare_versions(v1: str, v2: str) -> int:
    def parse(v):
        return tuple(int(p) for p in v.lstrip("^~>=<").split(".")[:3])
    try:
        p1, p2 = parse(v1), parse(v2)
        return -1 if p1 < p2 else (1 if p1 > p2 else 0)
    except (ValueError, IndexError):
        return 0


def is_version_current(version: str, latest: str, max_minor_behind: int = 2) -> bool:
    try:
        v = version.lstrip("^~>=<").split(".")
        l = latest.lstrip("^~>=<").split(".")
        if int(v[0]) != int(l[0]):
            return False
        return (int(l[1]) - int(v[1])) <= max_minor_behind
    except (ValueError, IndexError):
        return True
