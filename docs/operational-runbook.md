# Operational Runbook

This document describes the minimum operational flow for safe three-way matching runs.

## 1. Before each run

Confirm:
- correct runtime directory
- `.env` present and local-only
- input directories populated
- output directories writable
- runtime settings present
- current mode (export / API / MCP) understood

## 2. Safe execution modes

### Mode A: export-only
Preferred for:
- replay
- audit
- low-risk validation

### Mode B: API-assisted read-only
Preferred for:
- up-to-date retrieval with deterministic code paths

### Mode C: MCP-assisted review
Preferred for:
- operator-supervised inspection and exception handling

## 3. If a source is unavailable

### freee unavailable
- attempt export mode if available
- otherwise stop and record prerequisite failure

### kintone unavailable
- attempt export mode if available
- otherwise stop and record prerequisite failure

### evidence missing
- create review item
- do not infer document existence

## 4. If outputs cannot be written

Stop the run.
A batch that cannot persist results safely is not a valid completed batch.

## 5. If upstream write is requested

Require:
- explicit human approval
- explicit write scope
- clear target records
- rollback or reconciliation note
- run log entry describing the action

## 6. After each run

Review:
- status counts
- unresolved bundles
- prerequisite failures
- degraded mode flags
- logs for parser or adapter errors

## 7. Incident rule

If there is any suspicion that:
- source evidence was modified,
- credentials were exposed,
- or unintended upstream writes occurred,

stop further runs and escalate to the responsible operator or security lead.
