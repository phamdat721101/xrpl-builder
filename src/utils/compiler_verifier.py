"""Compiler verifier for XRPL WASM contracts via Docker."""

import logging
import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from typing import List, Optional

logger = logging.getLogger(__name__)

DOCKER_IMAGE = "xrplbuilder-verify"
CARGO_CHECK_TIMEOUT = 120


@dataclass
class CompileError:
    code: Optional[str]
    line: Optional[int]
    column: Optional[int]
    message: str
    suggestion: Optional[str] = None
    level: str = "error"


@dataclass
class CompileResult:
    success: bool
    errors: List[CompileError] = field(default_factory=list)
    raw_output: str = ""
    skipped: bool = False
    skip_reason: Optional[str] = None


def _docker_available() -> bool:
    try:
        r = subprocess.run(["docker", "info"], capture_output=True, timeout=5)
        if r.returncode != 0:
            return False
        r = subprocess.run(["docker", "image", "inspect", DOCKER_IMAGE], capture_output=True, timeout=5)
        return r.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def _parse_cargo_errors(output: str) -> List[CompileError]:
    errors = []
    pattern = re.compile(r"(error|warning)(?:\[([A-Z]\d+)\])?: (.+?)(?:\n\s*--> src/lib\.rs:(\d+):(\d+))?", re.DOTALL)
    for m in pattern.finditer(output):
        level, code, msg, line, col = m.groups()
        errors.append(CompileError(
            code=code, line=int(line) if line else None,
            column=int(col) if col else None, message=msg.strip(), level=level,
        ))
    return errors


def format_errors_for_llm(errors: List[CompileError]) -> str:
    return "\n".join(f"[{e.level}] Line {e.line}: {e.message}" for e in errors if e.level == "error")


def format_fix_guidance(errors: List[CompileError]) -> str:
    tips = []
    for e in errors:
        if e.code == "E0425":
            tips.append(f"Line {e.line}: Undefined name — check imports and spelling.")
        elif e.code == "E0308":
            tips.append(f"Line {e.line}: Type mismatch — verify types match expected signatures.")
        elif e.code:
            tips.append(f"Line {e.line}: {e.code} — {e.message}")
    return "\n".join(tips) if tips else "Review error messages and fix accordingly."


class CompilerVerifier:
    def __init__(self):
        self._available = _docker_available()

    def is_available(self) -> bool:
        return self._available

    def verify_wasm(self, code: str, cargo_toml: str) -> CompileResult:
        if not self._available:
            return CompileResult(success=False, skipped=True, skip_reason="Docker not available")
        tmpdir = tempfile.mkdtemp(prefix="xrpl_verify_")
        try:
            os.makedirs(os.path.join(tmpdir, "src"), exist_ok=True)
            with open(os.path.join(tmpdir, "Cargo.toml"), "w") as f:
                f.write(cargo_toml)
            with open(os.path.join(tmpdir, "src", "lib.rs"), "w") as f:
                f.write(code)
            result = subprocess.run(
                ["docker", "run", "--rm", "-v", f"{tmpdir}:/code", "-w", "/code",
                 DOCKER_IMAGE, "cargo", "build", "--target", "wasm32-unknown-unknown", "--release"],
                capture_output=True, text=True, timeout=CARGO_CHECK_TIMEOUT,
            )
            errors = _parse_cargo_errors(result.stderr)
            return CompileResult(success=result.returncode == 0, errors=errors, raw_output=result.stderr)
        except subprocess.TimeoutExpired:
            return CompileResult(success=False, raw_output="Build timed out")
        except Exception as e:
            return CompileResult(success=False, raw_output=str(e))
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)
