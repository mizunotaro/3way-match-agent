#!/usr/bin/env bash
set -euo pipefail

python -m json.tool .claude/settings.json >/dev/null
python -m json.tool .mcp.json >/dev/null
python -m json.tool scaffolds/claude-runtime/.claude/settings.json >/dev/null
python -m json.tool scaffolds/claude-runtime/.mcp.json >/dev/null
pytest -q

if command -v ruff >/dev/null 2>&1; then
  ruff check .
fi

if command -v mypy >/dev/null 2>&1; then
  mypy src
fi

if command -v bandit >/dev/null 2>&1; then
  bandit -q -r src || true
fi

if command -v pip-audit >/dev/null 2>&1; then
  pip-audit || true
fi
