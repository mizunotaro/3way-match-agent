# Runtime Package Spec

`scaffolds/claude-runtime/` is the package copied into the real execution environment for Claude Code + Cowork.

## Required runtime files
- `CLAUDE.md`
- `README.md`
- `.claude/settings.json`
- `.mcp.json`
- `.env.example`
- `config/data_sources.yaml`
- `config/matching_rules.yaml`
- `config/output_paths.yaml`
- `config/permissions.yaml`
- `prompts/*.md`
- `schemas/*.json`
- `templates/*.md`
- `scripts/freee_mcp.sh`
- `scripts/kintone_mcp.sh`

## Required runtime folders
- `workspace/input/evidence/`
- `workspace/input/freee_exports/`
- `workspace/input/kintone_exports/`
- `workspace/output/match_results/`
- `workspace/output/review_queue/`
- `workspace/output/reports/`
- `workspace/logs/`
- `workspace/.state/`

## Runtime contract

### Inputs
- evidence files are placed under `workspace/input/evidence/`
- exported CSV/JSON files from freee are placed under `workspace/input/freee_exports/`
- exported CSV/JSON files from kintone are placed under `workspace/input/kintone_exports/`

### Outputs
- structured match results go to `workspace/output/match_results/`
- unresolved or ambiguous cases go to `workspace/output/review_queue/`
- human-readable summaries go to `workspace/output/reports/`
- execution traces and logs go to `workspace/logs/`

### Local state
- MCP auth/session/cache state is stored under `workspace/.state/`
- local state must not be committed to git
- runtime must remain usable after directory copy, provided secrets are re-supplied and external tools are installed

## Runtime prerequisites

### Claude Code settings model
Claude Code uses project `.claude/settings.json` for team-shared settings, `.claude/settings.local.json` for local non-committed overrides, and project `.mcp.json` for MCP definitions.

### freee MCP prerequisites
- Node.js / npm available
- `npx freee-mcp configure` completed at least once in the runtime environment
- operator understands that freee MCP can expose write-capable tools such as POST/PUT/PATCH/DELETE wrappers.

### kintone MCP prerequisites
Either:
- `npm install -g @kintone/mcp-server`

Or:
- Node.js / npm available so `npx -y @kintone/mcp-server ...` can run

kintone credentials are supplied through `.env` or process environment variables.
