# Agent Instructions

## Test Coverage
- Maintain strictly 100% test coverage according to `pytest --cov`.
- You may use `# pragma: no cover` sparingly for blocks that truly cannot be tested (e.g. `ImportError` blocks in try/except around 3rd party lib imports, or `if __name__ == '__main__':`).
- Run `PYTHONPATH=. python -m pytest --cov=. --cov-report=term-missing` to verify.

## Framework Support
- Ensure the tool correctly handles frameworks defined in JSON. Currently `owasp.json`, `nist.json`, and `iso27001.json` are present.

## Modularization
- Tests are inside `tests/` and use pytest.
- `core/` contains helper scripts to maintain code clarity.
