# Development Guide

## Goal

Keep the repository generic, portable, explicit, and safe for future development by multiple coding agents and human contributors.

## Development policy

1. Treat the repository root as the engineering workspace.
2. Treat `scaffolds/claude-runtime/` as the deployable runtime template.
3. Do not place tenant-specific names, secrets, or irreversible write flows in shared files.
4. Keep runtime prompts, schemas, permissions, and MCP definitions synchronized.

## Change process

### Step 1: update development artifacts
Modify one or more of:
- `src/`
- `tests/`
- `docs/`
- `scripts/`

### Step 2: update runtime template when behavior changes
If execution behavior, storage paths, permissions, or prompts change, mirror the change into:
- `scaffolds/claude-runtime/CLAUDE.md`
- `scaffolds/claude-runtime/.claude/settings.json`
- `scaffolds/claude-runtime/.mcp.json`
- `scaffolds/claude-runtime/config/*.yaml`
- `scaffolds/claude-runtime/prompts/*.md`
- `scaffolds/claude-runtime/scripts/*.sh`

### Step 3: validate
Run:
```bash
pytest
python -m json.tool .claude/settings.json >/dev/null
python -m json.tool .mcp.json >/dev/null
python -m json.tool scaffolds/claude-runtime/.claude/settings.json >/dev/null
python -m json.tool scaffolds/claude-runtime/.mcp.json >/dev/null
```

### Step 4: review security boundaries
Confirm:
- `.env` is not committed
- runtime input paths are not writable by shared Claude settings
- output paths are explicit
- MCP wrappers do not embed secrets

## MCP development guidance

### freee MCP
- assume `freee-mcp` may expose write-capable tools
- do not bake autonomous write flows into shared prompts
- keep read-first / approve-before-write as the default policy
- remember freee's own repository states the project is under development and may contain unexpected bugs.

### kintone MCP
- do not hardcode credentials in `.mcp.json`
- source credentials from `.env` or the process environment only
- keep wrapper logic small and deterministic

## Files that should almost never contain environment-specific values
- `README.md`
- `docs/*`
- `CLAUDE.md`
- `.claude/settings.json`
- `.mcp.json`
- `config/*.yaml`

Environment-specific values belong in:
- `.env`
- `.claude/settings.local.json`
- user-level Claude Code settings
- OS-level secret stores
