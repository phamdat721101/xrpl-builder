"""Tests for all template modules — imports, selection, get, list, counts."""

import pytest

from src.templates.wasm_templates import select_wasm_template, get_wasm_template, list_wasm_templates, WasmTemplate
from src.templates.evm_templates import select_evm_template, get_evm_template, list_evm_templates, EvmTemplate
from src.templates.native_templates import select_native_template, get_native_template, list_native_templates, NativeTemplate
from src.templates.hooks_templates import select_hooks_template, get_hooks_template, list_hooks_templates, HooksTemplate
from src.templates.bridge_templates import select_bridge_template, get_bridge_template, list_bridge_templates, BridgeTemplate
from src.templates.frontend_templates import select_frontend_template, get_frontend_template, list_frontend_templates, FrontendTemplate
from src.templates.backend_templates import select_backend_template, get_backend_template, list_backend_templates, BackendTemplate
from src.templates.indexer_templates import select_indexer_template, get_indexer_template, list_indexer_templates, IndexerTemplate


class TestImports:
    def test_wasm_imports(self):
        assert WasmTemplate is not None

    def test_evm_imports(self):
        assert EvmTemplate is not None

    def test_native_imports(self):
        assert NativeTemplate is not None

    def test_hooks_imports(self):
        assert HooksTemplate is not None

    def test_bridge_imports(self):
        assert BridgeTemplate is not None

    def test_frontend_imports(self):
        assert FrontendTemplate is not None

    def test_backend_imports(self):
        assert BackendTemplate is not None

    def test_indexer_imports(self):
        assert IndexerTemplate is not None


class TestSelectTemplate:
    def test_wasm_select_counter(self):
        t = select_wasm_template("build a counter contract")
        assert t.name == "Counter"

    def test_wasm_select_token(self):
        t = select_wasm_template("create a token")
        assert "Token" in t.name or "token" in t.name.lower()

    def test_evm_select_erc20(self):
        t = select_evm_template("deploy an erc20 token")
        assert t.name == "ERC20 Token"

    def test_evm_select_nft(self):
        t = select_evm_template("create an nft collection")
        assert "NFT" in t.name

    def test_native_select_amm(self):
        t = select_native_template("create an amm pool")
        assert "AMM" in t.name

    def test_native_select_escrow(self):
        t = select_native_template("set up an escrow")
        assert "Escrow" in t.name or "escrow" in t.name.lower()

    def test_hooks_select_basic(self):
        t = select_hooks_template("create a basic hook")
        assert t.name == "Basic Hook"

    def test_hooks_select_filter(self):
        t = select_hooks_template("filter transactions")
        assert "Filter" in t.name or "filter" in t.name.lower()

    def test_bridge_select_axelar(self):
        t = select_bridge_template("bridge via axelar")
        assert "Axelar" in t.name

    def test_bridge_select_ibc(self):
        t = select_bridge_template("ibc transfer to cosmos")
        assert "IBC" in t.name

    def test_frontend_select_evm(self):
        t = select_frontend_template("build a metamask dapp")
        assert "EVM" in t.name

    def test_frontend_select_native(self):
        t = select_frontend_template("build an xrpl dapp")
        assert "XRPL" in t.name

    def test_backend_select_express(self):
        t = select_backend_template("simple express api")
        assert "Express" in t.name

    def test_backend_select_nestjs(self):
        t = select_backend_template("build a backend")
        assert "NestJS" in t.name

    def test_indexer_select(self):
        t = select_indexer_template("index events")
        assert t is not None


class TestGetTemplate:
    def test_wasm_get_unknown(self):
        assert get_wasm_template("nonexistent") is None

    def test_evm_get_unknown(self):
        assert get_evm_template("nonexistent") is None

    def test_native_get_unknown(self):
        assert get_native_template("nonexistent") is None

    def test_hooks_get_unknown(self):
        assert get_hooks_template("nonexistent") is None

    def test_bridge_get_unknown(self):
        assert get_bridge_template("nonexistent") is None

    def test_frontend_get_unknown(self):
        assert get_frontend_template("nonexistent") is None

    def test_backend_get_unknown(self):
        assert get_backend_template("nonexistent") is None

    def test_indexer_get_unknown(self):
        assert get_indexer_template("nonexistent") is None


class TestListTemplates:
    def test_wasm_list_nonempty(self):
        assert len(list_wasm_templates()) > 0

    def test_evm_list_nonempty(self):
        assert len(list_evm_templates()) > 0

    def test_native_list_nonempty(self):
        assert len(list_native_templates()) > 0

    def test_hooks_list_nonempty(self):
        assert len(list_hooks_templates()) > 0

    def test_bridge_list_nonempty(self):
        assert len(list_bridge_templates()) > 0

    def test_frontend_list_nonempty(self):
        assert len(list_frontend_templates()) > 0

    def test_backend_list_nonempty(self):
        assert len(list_backend_templates()) > 0

    def test_indexer_list_nonempty(self):
        assert len(list_indexer_templates()) > 0


class TestTemplateCounts:
    def test_wasm_count(self):
        assert len(list_wasm_templates()) == 4

    def test_evm_count(self):
        assert len(list_evm_templates()) == 3

    def test_native_count(self):
        assert len(list_native_templates()) == 5

    def test_hooks_count(self):
        assert len(list_hooks_templates()) == 2

    def test_bridge_count(self):
        assert len(list_bridge_templates()) == 3

    def test_frontend_count(self):
        assert len(list_frontend_templates()) == 2

    def test_backend_count(self):
        assert len(list_backend_templates()) == 2

    def test_indexer_count(self):
        assert len(list_indexer_templates()) == 1
