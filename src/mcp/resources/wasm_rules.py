WASM_CODING_RULES = {
    "name": "XRPL WASM Coding Rules",
    "version": "1.0.0",
    "description": "Guidelines for XRPL WASM smart contract development",
    "sdk": {"crate": "xrpl-wasm-stdlib", "rust_target": "wasm32-unknown-unknown"},
    "patterns": {
        "storage": {
            "description": "Use ContractData for persistent key-value storage",
            "example": "ContractData::set(key, value); let v = ContractData::get(key);",
        },
        "dispatch": {
            "description": "Use ContractCall for function dispatch/routing",
            "example": "match ContractCall::method() { \"transfer\" => transfer(args), _ => abort() }",
        },
        "events": {
            "description": "Emit events via emit_event helper",
            "example": 'emit_event("Transfer", &[from, to, amount]);',
        },
    },
    "abi_format": {
        "on_chain": "Binary-encoded ABI stored with contract",
        "human_readable": "JSON ABI for client integration",
    },
    "constraints": {
        "XLS-0101": "Max contract size limit for WASM bytecode",
        "XLS-0102": "Computational gas metering constraints",
        "no_floating_point": True,
        "deterministic_execution": True,
    },
    "project_structure": {
        "Cargo.toml": "Package config with wasm target",
        "src/lib.rs": "Contract entry point",
        "src/storage.rs": "ContractData storage helpers",
        "src/abi.rs": "ABI definitions",
    },
    "cargo_toml": '''[lib]
crate-type = ["cdylib"]

[dependencies]
xrpl-wasm-stdlib = "0.1"

[profile.release]
opt-level = "s"
lto = true
strip = true
panic = "abort"''',
}
