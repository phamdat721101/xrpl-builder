"""Pytest configuration and shared fixtures."""

import os
import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

if not os.environ.get("OPENROUTER_API_KEY"):
    os.environ["OPENROUTER_API_KEY"] = "test-dummy-key"

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


@pytest.fixture(scope="session")
def project_root():
    return Path(__file__).parent.parent


@pytest.fixture
def mock_llm_response():
    """Return a factory that creates mock LLM responses."""
    def _make(content="mock response"):
        mock = MagicMock()
        mock.return_value = content
        return mock
    return _make


@pytest.fixture
def mock_vectordb():
    """Mock VectorDB that returns empty results."""
    mock = MagicMock()
    mock.query.return_value = {"documents": [[]], "metadatas": [[]], "distances": [[]]}
    mock.add.return_value = None
    return mock
