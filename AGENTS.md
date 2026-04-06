# Repository Rules for Coding Agents

This repository is a **development repository** for a three-way matching system.
Do not treat the repository root as the production runtime package.

## Primary responsibilities at repository root
- maintain source code under `src/`
- maintain tests under `tests/`
- maintain reusable runtime template under `scaffolds/claude-runtime/`
- keep runtime template portable and generic

## Constraints
- do not introduce organization-specific names
- keep runtime template copyable to another environment
- prefer relative paths inside `scaffolds/claude-runtime/`
- never commit secrets or real evidence files
- update docs when runtime template structure changes

## When editing runtime template
- keep `CLAUDE.md`, `.claude/settings.json`, `.mcp.json`, and `config/*.yaml` consistent
- ensure `workspace/` remains empty except for placeholders
- keep output directories explicitly defined
