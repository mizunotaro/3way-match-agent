# Production Readiness Gap: “10 / 100” to “100 / 100”

This document explains what is still missing between:
- the current repository state (useful scaffold / governance baseline), and
- a truly production-grade three-way match platform.

The baseline assumption in this document is intentionally strict:
“100 / 100” means a system that can survive real operations, audits, upstream outages, malformed records, team turnover, dependency issues, and controlled release governance.

## 1. Summary diagnosis

The current repository is strong in:
- structural separation,
- prompt/runtime packaging,
- general safety posture,
- and initial scaffolding.

The current repository is weak or incomplete in:
- end-to-end execution guarantees,
- live integration hardening,
- strong configuration unification,
- full observability,
- CI quality gates,
- legal/compliance closure,
- and fail-safe operational readiness.

## 2. Missing items by category

## 2.1 Stability
Missing:
- deterministic batch identifiers
- guaranteed output persistence for every processed bundle
- restart-safe partial batch continuation
- replay-safe execution markers
- versioned result format migration rules

## 2.2 Robustness
Missing:
- structured exception taxonomy
- retry/backoff/jitter strategy for upstream calls
- timeout policies
- dead-letter routing for malformed inputs
- explicit handling for partial source outages

## 2.3 Reproducibility
Missing:
- stable sort order for all inputs
- golden-file tests for expected output payloads
- config snapshots embedded into batch reports
- execution manifest with source hashes and schema versions

## 2.4 Extensibility
Missing:
- formal adapter interface contracts
- parser plugin model for multiple document types
- line-level matching extension architecture
- support for additional ERP / workflow systems

## 2.5 Maintainability
Missing:
- richer inline type annotations and design-by-contract documentation
- full contributor guide and engineering workflow standards
- release notes / changelog policy
- stronger separation between domain logic and transport logic

## 2.6 Security
Missing:
- secret source inventory
- redaction library for logs/reports
- local file hash tracking for source evidence
- read-only execution enforcement beyond policy docs
- managed enterprise settings guidance
- incident playbook for suspected credential exposure

## 2.7 Performance
Missing:
- pagination-aware API readers
- bounded concurrency
- chunked ingestion
- large-batch memory profiling
- rate-limit adaptive scheduling

## 2.8 Syntax / configuration correctness
Missing:
- JSON / YAML schema validation in CI
- settings compatibility checks against Claude Code schema evolution
- MCP smoke tests
- runtime-package integrity checks after copy

## 2.9 Integration correctness
Missing:
- freee API contract tests
- kintone API contract tests
- MCP wrapper smoke tests
- failover logic from API/MCP to exports
- mutation-deny tests for read-only runs

## 2.10 Overall consistency
Missing:
- unified status taxonomy between docs, config, code, and runtime prompts
- single source of truth for path configuration
- single source of truth for match result schema and status names
- explicit compatibility matrix across runtime docs, code, and CI

## 2.11 OSS / license / compliance
Missing:
- dependency allowlist
- dependency review criteria
- SBOM generation
- third-party notice workflow
- vulnerability triage SLA
- legal sign-off record for chosen distribution model

## 3. Hard blockers before calling this “production-ready”

The following are hard blockers:
1. no fully hardened end-to-end runtime executor
2. no safe write-path gating for upstream mutation
3. no CI-enforced lint/type/security gates
4. no full audit / release / rollback runbook
5. no finalized OSS/legal clearance set

## 4. What 100 / 100 actually means

100 / 100 does **not** mean:
- maximum autonomy,
- no humans in the loop,
- or “the agent can do everything.”

100 / 100 means:
- the system behaves predictably,
- failure modes are bounded,
- upstream data is protected,
- outputs are auditable,
- operators know what to do when something breaks,
- and the repository can be safely maintained over time.
