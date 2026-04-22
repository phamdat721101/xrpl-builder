"""Pytest fixtures for MCP tools tests."""

import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))


@pytest.fixture
def mock_base_tool():
    """Fixture providing a BaseTool with mocked _call_llm."""
    with patch("src.mcp.tools.base.BaseTool._call_llm", return_value="mocked LLM response"):
        yield


@pytest.fixture
def mock_vectordb():
    """Mock VectorDB for tool tests."""
    mock = MagicMock()
    mock.query.return_value = {"documents": [[]], "metadatas": [[]], "distances": [[]]}
    return mock
