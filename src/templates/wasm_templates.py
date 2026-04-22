"""XRPL WASM contract templates following XLS-0101 patterns."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class WasmTemplate:
    name: str
    description: str
    contract_type: str  # utility, defi, token, nft
    files: dict[str, str]  # filename -> content
    cargo_toml: str
    lib_rs: str
    abi_definition: str
    keywords: list[str] = field(default_factory=list)


COUNTER_TEMPLATE = WasmTemplate(
    name="Counter",
    description="Basic counter contract with increment/decrement operations",
    contract_type="utility",
    files={},
    cargo_toml='''[package]
name = "xrpl-counter"
version = "0.1.0"
edition = "2021"

[lib]
crate-type = ["cdylib"]

[dependencies]
xrpl-wasm-stdlib = "0.1"

[profile.release]
opt-level = "s"
lto = true
strip = true
panic = "abort"
''',
    lib_rs='''#![no_std]
use xrpl_wasm_stdlib::prelude::*;

const KEY_COUNT: &[u8] = b"count";

#[no_mangle]
pub extern "C" fn init() {
    ContractData::set(KEY_COUNT, &0u64.to_le_bytes());
    emit_event("init", b"counter initialized");
}

#[no_mangle]
pub extern "C" fn increment() {
    let val = load_count() + 1;
    ContractData::set(KEY_COUNT, &val.to_le_bytes());
    emit_event("increment", &val.to_le_bytes());
}

#[no_mangle]
pub extern "C" fn decrement() {
    let val = load_count().saturating_sub(1);
    ContractData::set(KEY_COUNT, &val.to_le_bytes());
    emit_event("decrement", &val.to_le_bytes());
}

#[no_mangle]
pub extern "C" fn get_count() -> u64 {
    load_count()
}

fn load_count() -> u64 {
    ContractData::get(KEY_COUNT)
        .map(|b| u64::from_le_bytes(b.try_into().unwrap_or([0; 8])))
        .unwrap_or(0)
}

#[no_mangle]
pub extern "C" fn dispatch() {
    ContractCall::dispatch(&[
        ("init", init),
        ("increment", increment),
        ("decrement", decrement),
        ("get_count", get_count_wrapper),
    ]);
}

fn get_count_wrapper() {
    let val = get_count();
    ContractCall::return_value(&val.to_le_bytes());
}
''',
    abi_definition='''{
  "name": "Counter",
  "functions": [
    {"name": "init", "inputs": [], "outputs": []},
    {"name": "increment", "inputs": [], "outputs": []},
    {"name": "decrement", "inputs": [], "outputs": []},
    {"name": "get_count", "inputs": [], "outputs": [{"name": "count", "type": "uint64"}]}
  ],
  "events": [
    {"name": "init", "fields": [{"name": "msg", "type": "bytes"}]},
    {"name": "increment", "fields": [{"name": "value", "type": "uint64"}]},
    {"name": "decrement", "fields": [{"name": "value", "type": "uint64"}]}
  ]
}''',
    keywords=["counter", "basic", "simple", "starter", "hello"],
)

TOKEN_TEMPLATE = WasmTemplate(
    name="FungibleToken",
    description="Fungible token with transfer, approve, and allowance support",
    contract_type="token",
    files={},
    cargo_toml='''[package]
name = "xrpl-token"
version = "0.1.0"
edition = "2021"

[lib]
crate-type = ["cdylib"]

[dependencies]
xrpl-wasm-stdlib = "0.1"

[profile.release]
opt-level = "s"
lto = true
strip = true
panic = "abort"
''',
    lib_rs='''#![no_std]
use xrpl_wasm_stdlib::prelude::*;

const KEY_TOTAL_SUPPLY: &[u8] = b"total_supply";

fn balance_key(addr: &[u8]) -> [u8; 40] {
    let mut k = [0u8; 40];
    k[..8].copy_from_slice(b"balance_");
    let len = addr.len().min(32);
    k[8..8 + len].copy_from_slice(&addr[..len]);
    k
}

fn allowance_key(owner: &[u8], spender: &[u8]) -> [u8; 72] {
    let mut k = [0u8; 72];
    k[..8].copy_from_slice(b"approve_");
    let olen = owner.len().min(32);
    k[8..8 + olen].copy_from_slice(&owner[..olen]);
    let slen = spender.len().min(32);
    k[40..40 + slen].copy_from_slice(&spender[..slen]);
    k
}

fn load_u64(key: &[u8]) -> u64 {
    ContractData::get(key)
        .map(|b| u64::from_le_bytes(b.try_into().unwrap_or([0; 8])))
        .unwrap_or(0)
}

#[no_mangle]
pub extern "C" fn init() {
    let caller = ContractCall::caller();
    let supply: u64 = 1_000_000;
    ContractData::set(KEY_TOTAL_SUPPLY, &supply.to_le_bytes());
    ContractData::set(&balance_key(&caller), &supply.to_le_bytes());
    emit_event("init", &supply.to_le_bytes());
}

#[no_mangle]
pub extern "C" fn transfer() {
    let caller = ContractCall::caller();
    let (to, amount) = ContractCall::args::<([u8; 32], u64)>();
    let from_bal = load_u64(&balance_key(&caller));
    assert!(from_bal >= amount, "insufficient balance");
    ContractData::set(&balance_key(&caller), &(from_bal - amount).to_le_bytes());
    let to_bal = load_u64(&balance_key(&to));
    ContractData::set(&balance_key(&to), &(to_bal + amount).to_le_bytes());
    emit_event("transfer", &amount.to_le_bytes());
}

#[no_mangle]
pub extern "C" fn approve() {
    let caller = ContractCall::caller();
    let (spender, amount) = ContractCall::args::<([u8; 32], u64)>();
    ContractData::set(&allowance_key(&caller, &spender), &amount.to_le_bytes());
    emit_event("approve", &amount.to_le_bytes());
}

#[no_mangle]
pub extern "C" fn allowance() {
    let (owner, spender) = ContractCall::args::<([u8; 32], [u8; 32])>();
    let val = load_u64(&allowance_key(&owner, &spender));
    ContractCall::return_value(&val.to_le_bytes());
}

#[no_mangle]
pub extern "C" fn balance_of() {
    let addr = ContractCall::args::<[u8; 32]>();
    let val = load_u64(&balance_key(&addr));
    ContractCall::return_value(&val.to_le_bytes());
}

#[no_mangle]
pub extern "C" fn total_supply() {
    let val = load_u64(KEY_TOTAL_SUPPLY);
    ContractCall::return_value(&val.to_le_bytes());
}

#[no_mangle]
pub extern "C" fn dispatch() {
    ContractCall::dispatch(&[
        ("init", init),
        ("transfer", transfer),
        ("approve", approve),
        ("allowance", allowance as fn()),
        ("balance_of", balance_of as fn()),
        ("total_supply", total_supply as fn()),
    ]);
}
''',
    abi_definition='''{
  "name": "FungibleToken",
  "functions": [
    {"name": "init", "inputs": [], "outputs": []},
    {"name": "transfer", "inputs": [{"name": "to", "type": "address"}, {"name": "amount", "type": "uint64"}], "outputs": []},
    {"name": "balance_of", "inputs": [{"name": "addr", "type": "address"}], "outputs": [{"name": "balance", "type": "uint64"}]},
    {"name": "total_supply", "inputs": [], "outputs": [{"name": "supply", "type": "uint64"}]},
    {"name": "approve", "inputs": [{"name": "spender", "type": "address"}, {"name": "amount", "type": "uint64"}], "outputs": []},
    {"name": "allowance", "inputs": [{"name": "owner", "type": "address"}, {"name": "spender", "type": "address"}], "outputs": [{"name": "amount", "type": "uint64"}]}
  ],
  "events": [
    {"name": "transfer", "fields": [{"name": "amount", "type": "uint64"}]},
    {"name": "approve", "fields": [{"name": "amount", "type": "uint64"}]}
  ]
}''',
    keywords=["token", "fungible", "erc20", "transfer", "balance"],
)

ESCROW_TEMPLATE = WasmTemplate(
    name="Escrow",
    description="Time-locked escrow using ledger sequence for conditional release",
    contract_type="defi",
    files={},
    cargo_toml='''[package]
name = "xrpl-escrow"
version = "0.1.0"
edition = "2021"

[lib]
crate-type = ["cdylib"]

[dependencies]
xrpl-wasm-stdlib = "0.1"

[profile.release]
opt-level = "s"
lto = true
strip = true
panic = "abort"
''',
    lib_rs='''#![no_std]
use xrpl_wasm_stdlib::prelude::*;

const KEY_ESCROW_COUNT: &[u8] = b"escrow_count";

fn escrow_key(id: u64, field: &[u8]) -> [u8; 24] {
    let mut k = [0u8; 24];
    k[..8].copy_from_slice(&id.to_le_bytes());
    let len = field.len().min(16);
    k[8..8 + len].copy_from_slice(&field[..len]);
    k
}

fn load_u64(key: &[u8]) -> u64 {
    ContractData::get(key)
        .map(|b| u64::from_le_bytes(b.try_into().unwrap_or([0; 8])))
        .unwrap_or(0)
}

fn load_addr(key: &[u8]) -> [u8; 32] {
    ContractData::get(key)
        .map(|b| b.try_into().unwrap_or([0; 32]))
        .unwrap_or([0; 32])
}

#[no_mangle]
pub extern "C" fn create_escrow() {
    let caller = ContractCall::caller();
    let (recipient, amount, release_seq) = ContractCall::args::<([u8; 32], u64, u64)>();
    let id = load_u64(KEY_ESCROW_COUNT);
    ContractData::set(&escrow_key(id, b"sender"), &caller);
    ContractData::set(&escrow_key(id, b"recipient"), &recipient);
    ContractData::set(&escrow_key(id, b"amount"), &amount.to_le_bytes());
    ContractData::set(&escrow_key(id, b"release_seq"), &release_seq.to_le_bytes());
    ContractData::set(&escrow_key(id, b"active"), &1u64.to_le_bytes());
    ContractData::set(KEY_ESCROW_COUNT, &(id + 1).to_le_bytes());
    emit_event("escrow_created", &id.to_le_bytes());
}

#[no_mangle]
pub extern "C" fn release_escrow() {
    let id = ContractCall::args::<u64>();
    let current_seq = LedgerSequence::current();
    let release_seq = load_u64(&escrow_key(id, b"release_seq"));
    assert!(current_seq >= release_seq, "escrow not yet releasable");
    assert!(load_u64(&escrow_key(id, b"active")) == 1, "escrow not active");
    let recipient = load_addr(&escrow_key(id, b"recipient"));
    let amount = load_u64(&escrow_key(id, b"amount"));
    ContractData::set(&escrow_key(id, b"active"), &0u64.to_le_bytes());
    emit_event("escrow_released", &id.to_le_bytes());
    let _ = (recipient, amount); // transfer handled by runtime
}

#[no_mangle]
pub extern "C" fn cancel_escrow() {
    let caller = ContractCall::caller();
    let id = ContractCall::args::<u64>();
    let sender = load_addr(&escrow_key(id, b"sender"));
    assert!(caller == sender, "only sender can cancel");
    assert!(load_u64(&escrow_key(id, b"active")) == 1, "escrow not active");
    let current_seq = LedgerSequence::current();
    let release_seq = load_u64(&escrow_key(id, b"release_seq"));
    assert!(current_seq < release_seq, "escrow already releasable");
    ContractData::set(&escrow_key(id, b"active"), &0u64.to_le_bytes());
    emit_event("escrow_cancelled", &id.to_le_bytes());
}

#[no_mangle]
pub extern "C" fn dispatch() {
    ContractCall::dispatch(&[
        ("create_escrow", create_escrow),
        ("release_escrow", release_escrow),
        ("cancel_escrow", cancel_escrow),
    ]);
}
''',
    abi_definition='''{
  "name": "Escrow",
  "functions": [
    {"name": "create_escrow", "inputs": [{"name": "recipient", "type": "address"}, {"name": "amount", "type": "uint64"}, {"name": "release_seq", "type": "uint64"}], "outputs": []},
    {"name": "release_escrow", "inputs": [{"name": "id", "type": "uint64"}], "outputs": []},
    {"name": "cancel_escrow", "inputs": [{"name": "id", "type": "uint64"}], "outputs": []}
  ],
  "events": [
    {"name": "escrow_created", "fields": [{"name": "id", "type": "uint64"}]},
    {"name": "escrow_released", "fields": [{"name": "id", "type": "uint64"}]},
    {"name": "escrow_cancelled", "fields": [{"name": "id", "type": "uint64"}]}
  ]
}''',
    keywords=["escrow", "timelock", "lock", "release", "conditional"],
)

DEX_INTEGRATION_TEMPLATE = WasmTemplate(
    name="DexIntegration",
    description="DEX interaction via XRPL native OfferCreate/OfferCancel",
    contract_type="defi",
    files={},
    cargo_toml='''[package]
name = "xrpl-dex"
version = "0.1.0"
edition = "2021"

[lib]
crate-type = ["cdylib"]

[dependencies]
xrpl-wasm-stdlib = "0.1"

[profile.release]
opt-level = "s"
lto = true
strip = true
panic = "abort"
''',
    lib_rs='''#![no_std]
use xrpl_wasm_stdlib::prelude::*;

const KEY_OFFER_COUNT: &[u8] = b"offer_count";

fn offer_key(id: u64, field: &[u8]) -> [u8; 24] {
    let mut k = [0u8; 24];
    k[..8].copy_from_slice(&id.to_le_bytes());
    let len = field.len().min(16);
    k[8..8 + len].copy_from_slice(&field[..len]);
    k
}

fn load_u64(key: &[u8]) -> u64 {
    ContractData::get(key)
        .map(|b| u64::from_le_bytes(b.try_into().unwrap_or([0; 8])))
        .unwrap_or(0)
}

#[no_mangle]
pub extern "C" fn place_offer() {
    let caller = ContractCall::caller();
    let (taker_pays, taker_gets) = ContractCall::args::<(u64, u64)>();
    let id = load_u64(KEY_OFFER_COUNT);
    ContractData::set(&offer_key(id, b"owner"), &caller);
    ContractData::set(&offer_key(id, b"taker_pays"), &taker_pays.to_le_bytes());
    ContractData::set(&offer_key(id, b"taker_gets"), &taker_gets.to_le_bytes());
    ContractData::set(&offer_key(id, b"active"), &1u64.to_le_bytes());
    ContractData::set(KEY_OFFER_COUNT, &(id + 1).to_le_bytes());
    // Emit OfferCreate to XRPL native DEX
    XrplTransaction::submit(TxType::OfferCreate {
        taker_pays,
        taker_gets,
    });
    emit_event("offer_placed", &id.to_le_bytes());
}

#[no_mangle]
pub extern "C" fn cancel_offer() {
    let caller = ContractCall::caller();
    let id = ContractCall::args::<u64>();
    let owner = ContractData::get(&offer_key(id, b"owner"))
        .unwrap_or_default();
    assert!(caller == owner.as_slice(), "only owner can cancel");
    assert!(load_u64(&offer_key(id, b"active")) == 1, "offer not active");
    ContractData::set(&offer_key(id, b"active"), &0u64.to_le_bytes());
    XrplTransaction::submit(TxType::OfferCancel { offer_id: id });
    emit_event("offer_cancelled", &id.to_le_bytes());
}

#[no_mangle]
pub extern "C" fn get_offers() {
    let count = load_u64(KEY_OFFER_COUNT);
    ContractCall::return_value(&count.to_le_bytes());
}

#[no_mangle]
pub extern "C" fn dispatch() {
    ContractCall::dispatch(&[
        ("place_offer", place_offer),
        ("cancel_offer", cancel_offer),
        ("get_offers", get_offers as fn()),
    ]);
}
''',
    abi_definition='''{
  "name": "DexIntegration",
  "functions": [
    {"name": "place_offer", "inputs": [{"name": "taker_pays", "type": "uint64"}, {"name": "taker_gets", "type": "uint64"}], "outputs": []},
    {"name": "cancel_offer", "inputs": [{"name": "id", "type": "uint64"}], "outputs": []},
    {"name": "get_offers", "inputs": [], "outputs": [{"name": "count", "type": "uint64"}]}
  ],
  "events": [
    {"name": "offer_placed", "fields": [{"name": "id", "type": "uint64"}]},
    {"name": "offer_cancelled", "fields": [{"name": "id", "type": "uint64"}]}
  ]
}''',
    keywords=["dex", "offer", "trade", "swap", "exchange", "orderbook"],
)

# All templates indexed by name
WASM_TEMPLATES: dict[str, WasmTemplate] = {
    t.name: t for t in [COUNTER_TEMPLATE, TOKEN_TEMPLATE, ESCROW_TEMPLATE, DEX_INTEGRATION_TEMPLATE]
}

# Keyword -> template name mapping (built once)
_KEYWORD_MAP: dict[str, str] = {}
for _t in WASM_TEMPLATES.values():
    for _kw in _t.keywords:
        _KEYWORD_MAP[_kw] = _t.name


def select_wasm_template(prompt: str) -> WasmTemplate:
    """Select best template via keyword matching; fallback to Counter."""
    lower = prompt.lower()
    for kw, name in _KEYWORD_MAP.items():
        if kw in lower:
            return WASM_TEMPLATES[name]
    return COUNTER_TEMPLATE


def get_wasm_template(name: str) -> Optional[WasmTemplate]:
    """Get template by exact name."""
    return WASM_TEMPLATES.get(name)


def list_wasm_templates() -> list[dict]:
    """List all templates as summary dicts."""
    return [
        {"name": t.name, "description": t.description, "contract_type": t.contract_type, "keywords": t.keywords}
        for t in WASM_TEMPLATES.values()
    ]
