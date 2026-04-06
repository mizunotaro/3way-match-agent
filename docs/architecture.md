# Architecture

## 1. Repository split

### 1.1 Development layer (repository root)
Purpose:
- design
- scaffold authoring
- code and tests
- documentation and governance
- future support for multiple coding agents (OpenCode, GLM, Codex, Claude Code)

Main directories:
- `src/`
- `tests/`
- `docs/`
- `scripts/`
- `.claude/`
- `.mcp.json`

### 1.2 Runtime layer (`scaffolds/claude-runtime/`)
Purpose:
- portable execution package for Claude Code + Cowork
- can be copied into a separate runtime directory
- keeps runtime rules, prompts, schemas, MCP settings, and workspace layout together

Main directories:
- `.claude/`
- `config/`
- `prompts/`
- `schemas/`
- `templates/`
- `scripts/`
- `workspace/`

## 2. Connection modes

### 2.1 File/export mode
Used for:
- early PoC
- low-risk validation
- offline replay
- audit and deterministic re-run

Inputs:
- `workspace/input/evidence/`
- `workspace/input/freee_exports/`
- `workspace/input/kintone_exports/`

### 2.2 MCP mode
Used for:
- interactive inspection in Claude Code / Cowork
- assisted retrieval from freee / kintone
- approved operations where the operator intentionally enables them

Provided MCP definitions:
- root `.mcp.json`
- runtime `.mcp.json`

Wrapper scripts:
- `scripts/mcp/freee_mcp.sh`
- `scripts/mcp/kintone_mcp.sh`
- `scaffolds/claude-runtime/scripts/freee_mcp.sh`
- `scaffolds/claude-runtime/scripts/kintone_mcp.sh`

## 3. Security boundaries

### 3.1 Shared repository
- no secrets committed
- no real evidence committed
- no persistent auth state committed

### 3.2 Runtime package
- input directories are read-only from Claude's perspective
- output and log directories are writable
- `.env` is not readable by shared settings rules
- MCP state is stored under `workspace/.state/` and ignored by git

## 4. MCP-specific design notes

### freee MCP
The repository uses a wrapper around `npx freee-mcp`. The wrapper isolates HOME / XDG directories into a local state directory so the runtime package remains portable and authentication state does not spill into unrelated user directories. freee's official repository documents `npx freee-mcp configure` and a Claude config example using `"command": "npx", "args": ["freee-mcp"]`.

### kintone MCP
The repository uses a wrapper that sources `.env` and starts `kintone-mcp-server` with `--base-url`, `--username`, and `--password`. The official kintone MCP documentation shows both global install and CLI launch, and states the same values can be provided through `KINTONE_BASE_URL`, `KINTONE_USERNAME`, and `KINTONE_PASSWORD`.

## 5. Operational principle

This repository does **not** treat MCP as the source of truth for matching logic. Matching policy remains in project-controlled prompts, schemas, configuration files, and code. MCP is a connection layer, not the business rule engine.
