# Production Target Blueprint (“100 / 100” State)

This document describes the target state for a fully governed, production-grade three-way matching system built from this repository.

## 1. Core design thesis

The system should be built as a **policy-controlled decision support and execution platform**, not as an unconstrained autonomous agent.

The target system has three clearly separated planes:

1. **Control plane**
   - repository
   - prompts
   - schemas
   - CI / policy
   - release governance

2. **Execution plane**
   - batch runner / runtime
   - API clients
   - MCP wrappers
   - output writers
   - logs and state

3. **Approval plane**
   - human review
   - exception routing
   - upstream write authorization
   - audit trail

## 2. Preferred technical architecture

### 2.1 Local-first deterministic batch core
The matching engine should run locally or in a controlled execution container and consume:
- exported data,
- or API-fetched snapshots cached locally,
- plus evidence references.

Why:
- reproducibility
- auditability
- easier rollback
- less coupling to LLM session state

### 2.2 APIs for stable system integration
Use direct APIs for:
- reliable data pulls
- typed and paginated fetches
- retry logic
- controlled updates with explicit application code

### 2.3 MCP for operator-assistive workflows
Use MCP for:
- human-supervised retrieval
- exploratory review
- guided triage
- one-off lookups
- controlled operational support

Do **not** make MCP the primary source of deterministic batch execution.

## 3. Data flow target

### Phase A. Source acquisition
- fetch from freee API or exports
- fetch from kintone API or exports
- discover evidence files
- validate source availability

### Phase B. Source normalization
- normalize identifiers
- normalize vendor names
- normalize amounts
- normalize dates
- preserve raw source references

### Phase C. Matching
- primary key pass
- composite key pass
- conflict detection
- split delivery / split invoice detection
- exception contract routing

### Phase D. Output
- write JSON result per bundle
- write review item per unresolved bundle
- write batch report
- write decision log

### Phase E. Optional writeback
- only after human approval
- only through explicit write workflow
- only with idempotency tokens / duplicate prevention

## 4. Required software qualities

## 4.1 Stability
- stable file names
- stable result schema
- stable configuration versioning
- stable batch id derivation

## 4.2 Robustness
- retries with capped exponential backoff
- circuit-breaker behavior for repeated upstream failures
- fallback from API/MCP to export mode where possible
- dead-letter directory for malformed records

## 4.3 Reproducibility
- capture config version in outputs
- record source file hashes where feasible
- record schema version in results
- deterministic sort order

## 4.4 Extensibility
- pluggable parser interfaces
- pluggable source adapters
- versioned rule files
- clear compatibility boundaries

## 4.5 Maintainability
- strict typing
- linting
- code review policy
- changelog / release policy
- architecture decision records for major changes

## 4.6 Security
- no secrets in git
- input immutability
- output-only writes
- credential rotation policy
- audit-safe logging
- managed settings path for enterprise constraints

## 4.7 Performance
- pagination
- batching
- incremental writes
- concurrency control
- memory-safe processing

## 5. Fail-safe design

The system must fail toward one of these safe states:
- `review_queue`
- `deferred_batch`
- `export_mode_fallback`
- `read_only_completed`

The system must never fail toward:
- silent data loss
- silent upstream mutation
- source evidence corruption
- hidden partial writes

## 6. Testing target

A 100 / 100 implementation requires:
- unit tests
- fixture/golden tests
- mock integration tests
- configuration validation tests
- runtime copy/integrity tests
- performance regression tests
- failure-path tests
- MCP smoke tests

## 7. Release target

The release process should include:
- CI pass
- security scan pass
- dependency audit pass
- documentation sync check
- schema compatibility check
- release note generation
- rollback package creation

## 8. Human-in-the-loop target

A mature system still keeps humans in the loop for:
- unresolved matches
- policy exceptions
- upstream writes
- vendor disputes
- missing evidence escalation
- accounting-impacting overrides
