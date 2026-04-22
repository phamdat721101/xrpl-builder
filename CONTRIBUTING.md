# Contributing to XRPLBuilder

## Getting Started

```bash
# Clone and setup
git clone https://github.com/xrplbuilder/xrpl-builder.git
cd xrpl-builder
conda env create -f environment.yml
conda activate xrplbuilder
pip install -e '.[dev]'

# Install Playwright for scraping
playwright install chromium

# Create a branch
git checkout -b feat/your-feature-name
```

## Adding New Tools

1. Create a tool class in `src/mcp/tools/` inheriting from `BaseTool`
2. Define `name`, `description`, and `input_schema`
3. Implement the `execute()` method
4. Register it in `src/mcp/tools/__init__.py`
5. Add a tool definition in `src/mcp/server.py` TOOL_DEFINITIONS
6. Add tests in `tests/mcp_tools/`

## Adding New Data Sources

1. Add entries to `sources.json`
2. Run the scraper: `python -m scraper.run`
3. Build embeddings: `python -m src.preprocessing.processor`
4. Verify: `python scripts/audit_data.py`

## Code Formatting

```bash
ruff check .          # lint
ruff check --fix .    # auto-fix
```

Config in `pyproject.toml` — line length 100, target Python 3.11.

## Commit Guidelines

Use [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` — New feature
- `fix:` — Bug fix
- `docs:` — Documentation changes
- `test:` — Adding or updating tests
- `refactor:` — Code refactoring

## Pull Requests

1. One feature or fix per PR
2. Update docs for architectural changes
3. Add tests for new tools
4. Ensure `pytest tests/ -v` passes
5. Ensure `ruff check .` passes
