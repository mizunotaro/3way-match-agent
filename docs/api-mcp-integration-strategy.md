# API / MCP Integration Strategy

This repository supports both direct API integration and MCP-based integration, but they serve different purposes.

## 1. Guiding principle

Use the most deterministic integration path that still satisfies the operational requirement.

The order of preference is:
1. export mode
2. direct API mode
3. MCP mode

This ordering is based on operational safety, repeatability, and auditability.

## 2. When to use exports

Use exports when you need:
- offline replay
- audit review
- stable batch input snapshots
- low-risk validation
- incident recovery

Exports are usually the safest fallback mode.

## 3. When to use direct APIs

Use direct APIs when you need:
- predictable response formats
- explicit pagination control
- retry and timeout control
- typed parsing
- deterministic service behavior
- tightly controlled upstream writes

Direct APIs are the preferred foundation for production automation.

## 4. When to use MCP

Use MCP when you need:
- interactive investigation
- Claude Code or Cowork access to upstream tools
- exploratory review workflows
- guided retrieval during exception handling
- operator-assisted operational support

MCP should not be the only path for production-critical automation.

## 5. freee strategy

Recommended order:
1. export mode for initial PoC and replay
2. direct API mode for stable batch retrieval and write-controlled flows
3. MCP mode for operator-guided review and selective retrieval

### Recommended policy
- batch ingestion: API/export
- interactive diagnosis: MCP
- writeback: explicit API write path with approval gate

## 6. kintone strategy

Recommended order:
1. export mode for deterministic snapshots
2. direct API mode for stable record reads/controlled writes
3. MCP mode for interactive form/app/record review

### Recommended policy
- batch ingestion: API/export
- interactive record inspection: MCP
- bulk writes: direct API workflow with explicit approval

## 7. Fallback strategy

If API fails:
- fall back to the latest known export snapshot if policy allows
- mark the batch as degraded
- record the degraded mode in the batch report

If MCP fails:
- do not block the batch if equivalent export/API data is already available
- route the missing fields to review

If both API and MCP fail:
- do not mutate upstream systems
- operate in read-only export mode if possible
- otherwise stop the batch and emit a prerequisite failure report

## 8. Mutation policy

Never allow ambiguous write behavior.
If a run is intended to be read-only, all mutation paths must be disabled by:
- configuration,
- permissions,
- and workflow instructions.

## 9. Operational recommendation

For production:
- use API clients for the system core
- keep MCP available for human-supervised review
- keep export mode available as the deterministic fallback path
