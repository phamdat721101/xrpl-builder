"""ABI extractor for XRPL WASM (Rust) and Solidity contracts."""

import re
import json


def extract_wasm_abi(rust_code: str) -> list[dict]:
    """Extract function signatures from Rust WASM code (#[no_mangle] pub extern "C" fns)."""
    fns = []
    for m in re.finditer(r'#\[no_mangle\]\s*pub\s+extern\s+"C"\s+fn\s+(\w+)\s*\(([^)]*)\)(?:\s*->\s*(\S+))?', rust_code):
        name, params, ret = m.group(1), m.group(2).strip(), m.group(3)
        if name == "dispatch":
            continue
        inputs = []
        if params:
            for p in params.split(","):
                p = p.strip()
                if ":" in p:
                    pname, ptype = p.split(":", 1)
                    inputs.append({"name": pname.strip(), "type": ptype.strip()})
        fn_def = {"name": name, "inputs": inputs, "outputs": []}
        if ret:
            fn_def["outputs"] = [{"name": "result", "type": ret}]
        fns.append(fn_def)
    return fns


def extract_solidity_abi(sol_code: str) -> list[dict]:
    """Extract function signatures from Solidity code."""
    fns = []
    for m in re.finditer(r'function\s+(\w+)\s*\(([^)]*)\)\s*(?:public|external)[^{]*', sol_code):
        name, params = m.group(1), m.group(2).strip()
        inputs = []
        if params:
            for p in params.split(","):
                parts = p.strip().split()
                if len(parts) >= 2:
                    inputs.append({"name": parts[-1], "type": parts[0]})
        fns.append({"name": name, "inputs": inputs, "outputs": []})
    return fns
