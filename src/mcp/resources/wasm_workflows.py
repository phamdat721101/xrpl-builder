WASM_BUILD_WORKFLOW = {
    "name": "Build XRPL WASM Contract",
    "steps": [
        {"step": 1, "name": "Install toolchain", "command": "rustup target add wasm32-unknown-unknown"},
        {"step": 2, "name": "Build", "command": "cargo build --target wasm32-unknown-unknown --release"},
        {"step": 3, "name": "Verify output", "check": "target/wasm32-unknown-unknown/release/*.wasm"},
    ],
    "optimization": {"opt_level": "s", "lto": True, "strip": True, "panic": "abort"},
}

WASM_DEPLOY_WORKFLOW = {
    "name": "Deploy XRPL WASM Contract",
    "steps": [
        {"step": 1, "name": "Build WASM", "command": "cargo build --target wasm32-unknown-unknown --release"},
        {"step": 2, "name": "Read WASM bytes", "code": "const wasm = fs.readFileSync('target/wasm32-unknown-unknown/release/contract.wasm');"},
        {"step": 3, "name": "Submit ContractCreate", "code": """const tx = {
    TransactionType: 'ContractCreate',
    Account: wallet.address,
    ContractCode: wasm.toString('hex'),
};
const result = await client.submitAndWait(tx, { wallet });"""},
    ],
    "prerequisites": ["xrpl.js installed", "Funded XRPL wallet", "Compiled WASM binary"],
}

WASM_TEST_WORKFLOW = {
    "name": "Test XRPL WASM Contract",
    "steps": [
        {"step": 1, "name": "Unit tests", "command": "cargo test"},
        {"step": 2, "name": "Integration setup", "description": "Connect to XRPL testnet via xrpl.js"},
        {"step": 3, "name": "Deploy to testnet", "description": "Use ContractCreate on testnet"},
        {"step": 4, "name": "Invoke contract", "description": "Send ContractCall transactions and verify state"},
    ],
    "frameworks": {"unit": "cargo test", "integration": "xrpl.js + testnet"},
}
