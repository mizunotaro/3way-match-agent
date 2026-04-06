# 3way-match-agent

`3way-match-agent` is a **generic engineering repository** for designing, implementing, and governing a controlled three-way matching workflow across:
- purchase-order-side records,
- delivery evidence,
- invoice evidence,
- and integration layers connected to systems such as **freee** and **kintone**.

This repository intentionally separates:
1. the **engineering workspace** used by humans and coding agents, and
2. the **portable runtime package** used in a separate execution environment for **Claude Code + Cowork**.

The project stays tenant-neutral by design. No tenant name, irreversible business action, or secret is intended to live in version-controlled shared files.

---

## 1. Executive summary

### What this repository is
This repository is a **production-oriented scaffold and governance baseline** for a three-way matching system.
It contains:
- repository structure,
- runtime packaging,
- Claude Code / Cowork instructions,
- MCP definitions,
- adapter boundaries,
- matching-logic scaffolding,
- tests,
- and operational documentation.

### What this repository is not
It is **not yet** a full production-grade autonomous three-way matching service.
At the current stage, it should be treated as:
- a strong design baseline,
- a controlled PoC scaffold,
- and a governance-first runtime template.

A true “100/100” target state requires additional work in:
- connection hardening,
- idempotent execution,
- retry and backoff,
- deterministic output persistence,
- complete schema validation,
- security enforcement,
- CI/CD quality gates,
- SBOM / OSS compliance,
- operational runbooks,
- and fail-safe handling.

See:
- `docs/production-readiness-gap.md`
- `docs/production-target-blueprint.md`
- `docs/api-mcp-integration-strategy.md`
- `docs/oss-compliance-and-license-plan.md`

---

## 2. Repository goals

The repository is designed around the following goals:

1. **Stability**  
   Changes should be incremental, testable, and observable.

2. **Robustness**  
   Malformed inputs, partial failures, and upstream API issues must fail safely.

3. **Reproducibility**  
   The same input set should yield the same outputs under the same rule set.

4. **Extensibility**  
   Integrations, matching rules, document parsers, and writers should remain replaceable.

5. **Maintainability**  
   Humans, OpenCode, Claude Code, Codex, and future coding agents should all be able to work in the repository without hidden assumptions.

6. **Security**  
   Secret handling, evidence integrity, upstream mutation boundaries, and local permissions must be explicit.

7. **Performance**  
   The design must scale from small controlled PoCs to larger, governed batch execution.

8. **Compliance and governance**  
   Licensing, dependency provenance, auditability, and approval gates must be documented and enforceable.

---

## 3. Repository layers

### 3.1 Development layer (repository root)
The repository root is the **engineering workspace**.
It is intended for:
- human contributors,
- OpenCode,
- Z.AI GLM,
- Claude Code,
- Codex,
- CI runners,
- and future engineering automation.

Typical work here includes:
- editing code,
- authoring prompts,
- maintaining schemas,
- adding tests,
- updating governance documents,
- and generating deployable runtime templates.

Main directories:
- `src/` — implementation scaffold
- `tests/` — automated tests and fixtures
- `docs/` — architecture, governance, runbooks, and target-state design
- `scripts/` — helper scripts and wrappers
- `.claude/` — project-scoped Claude Code development settings
- `.mcp.json` — project-scoped MCP definitions for development
- `.github/workflows/` — CI templates and quality gates

### 3.2 Runtime layer (`scaffolds/claude-runtime/`)
This is the **portable runtime template**.
It is designed to be copied into a separate execution environment and then used by:
- Claude Code,
- Claude Cowork,
- or a human operator supervising those tools.

The runtime package contains:
- a runtime `CLAUDE.md`,
- runtime `.claude/settings.json`,
- runtime `.mcp.json`,
- prompts,
- schemas,
- output directory definitions,
- and a controlled workspace layout.

The runtime package must remain:
- self-contained,
- portable,
- generic,
- and safe to copy.

---

## 4. High-level architecture

```text
Upstream sources
  ├─ freee exports / API / MCP
  ├─ kintone exports / API / MCP
  └─ evidence files (PDF, scans, email attachments)

        ↓ ingest

Normalization layer
  ├─ identifier normalization
  ├─ vendor normalization
  ├─ amount/date normalization
  └─ source reference preservation

        ↓

Candidate bundling
  ├─ primary keys
  ├─ fallback composite keys
  └─ ambiguity detection

        ↓

Three-way match evaluation
  ├─ completeness checks
  ├─ mismatch classification
  ├─ confidence scoring
  └─ review escalation

        ↓

Controlled outputs
  ├─ machine-readable results
  ├─ review queue items
  ├─ summary reports
  └─ logs / audit traces
```

Core principle:
**business rules belong inside the repository; connectivity belongs in adapters or MCP wrappers; external systems are not the matching engine.**

---

## 5. Design principles

### 5.1 Read first, write later
The default posture is:
- read from upstream,
- match locally,
- review locally,
- write upstream only through explicit human-approved workflows.

### 5.2 Idempotency first
Any future batch runner must ensure:
- rerunning the same input batch does not corrupt outputs,
- duplicate upstream updates are prevented,
- and the same bundle id always maps to the same processing identity.

### 5.3 Evidence preservation
Inputs are immutable.
No process should:
- rename source evidence,
- edit source evidence,
- delete source evidence,
- or rewrite original exports.

### 5.4 Safe degradation
When upstream connections fail:
- prefer exports over live calls,
- prefer review queue over silent drops,
- and prefer local persistence over memory-only execution.

### 5.5 Generic repository, environment-specific runtime
The repository must remain generic.
Environment-specific values belong in:
- `.env` (runtime-local),
- `.claude/settings.local.json`,
- user-level Claude Code settings,
- or enterprise-managed settings.

---

## 6. Connection strategy: exports, APIs, and MCP

This project intentionally supports **three integration modes**.

### 6.1 File/export mode
Use when you need:
- deterministic replay,
- low-risk validation,
- offline analysis,
- audit-friendly operation,
- or an initial PoC.

Inputs come from:
- `workspace/input/freee_exports/`
- `workspace/input/kintone_exports/`
- `workspace/input/evidence/`

This is the preferred early hardening mode.

### 6.2 Direct API mode
Use when you need:
- deterministic service behavior,
- explicit retries,
- typed response parsing,
- pagination control,
- rate-limit handling,
- and controlled upstream mutation.

This is the preferred mode for:
- stable services,
- schedulers,
- and governed batch execution.

### 6.3 MCP mode
Use when you need:
- interactive operator-assisted inspection,
- Claude Code or Cowork access to upstream tools,
- exploratory triage,
- or guided retrieval during human review.

MCP is powerful, but it is not the safest default for autonomous write flows.
The repository therefore treats MCP as:
- a **tooling and retrieval layer**, not
- the **business-rule source of truth**.

For details, see `docs/api-mcp-integration-strategy.md`.

---

## 7. Why the runtime package exists

The files required to **execute** a three-way match workflow with Claude Code + Cowork are not the same as the files required to **develop** the repository.

The runtime package isolates:
- runtime instructions,
- runtime prompts,
- runtime permissions,
- runtime MCP definitions,
- runtime schemas,
- and runtime workspace directories.

This separation allows you to:
- copy the runtime package into a clean execution environment,
- avoid mixing engineering work with business-operation execution,
- and keep the engineering repository reusable and generic.

---

## 8. Current maturity vs. target maturity

### 8.1 Current maturity
The current repository should be understood as:
- **strong scaffold quality**,
- **strong documentation baseline**,
- **strong runtime packaging baseline**,
- **partial test coverage**,
- **non-production integration hardening**.

It is **not yet** 100/100 production-ready.

### 8.2 Target maturity (“100/100”)
A true 100/100 target state would include, at minimum:
- deterministic end-to-end runtime execution,
- schema validation at ingress and egress,
- idempotent output handling,
- stable batch ids,
- robust exception taxonomy,
- live API integration with retry/backoff,
- safe fallback to exports,
- read/write permission segmentation,
- immutable evidence policy,
- CI/CD with tests, lint, typing, security, and audit checks,
- SBOM generation,
- dependency and license review,
- release process and rollback plan,
- operational runbooks,
- and incident-ready logging.

See `docs/production-target-blueprint.md`.

---

## 9. Directory structure

```text
3way-match-agent/
├─ .claude/
│  └─ settings.json
├─ .github/
│  └─ workflows/
│     └─ ci.yml
├─ docs/
│  ├─ architecture.md
│  ├─ development-guide.md
│  ├─ runtime-package-spec.md
│  ├─ production-readiness-gap.md
│  ├─ production-target-blueprint.md
│  ├─ api-mcp-integration-strategy.md
│  ├─ oss-compliance-and-license-plan.md
│  └─ operational-runbook.md
├─ scripts/
│  ├─ check_all.sh
│  ├─ copy_runtime_scaffold.sh
│  └─ mcp/
├─ scaffolds/
│  └─ claude-runtime/
├─ src/
│  └─ three_way_match_agent/
├─ tests/
├─ .editorconfig
├─ .gitignore
├─ .mcp.json
├─ AGENTS.md
├─ CLAUDE.md
├─ CONTRIBUTING.md
├─ README.md
├─ README_en.md
├─ SECURITY.md
└─ pyproject.toml
```

---

## 10. Quality strategy

The repository is moving toward a quality model with the following gates:
- formatting and linting,
- static typing,
- tests,
- configuration validation,
- dependency audit,
- security scan,
- and reproducible runtime packaging.

Starter files are included for:
- `pytest`
- `ruff`
- `mypy`
- `bandit`
- `pip-audit`
- `pre-commit`
- GitHub Actions CI

These are guardrails, not proof of full production readiness.

---

## 11. Security model

### Secrets
Secrets must never be committed.
Use:
- `.env` in runtime instances,
- user-level secret stores,
- or enterprise secret injection.

### Evidence integrity
Source evidence is immutable.

### Upstream mutation
No autonomous upstream mutation is allowed unless:
- the workflow explicitly allows it,
- the operator approves it,
- and the system can record what changed and why.

### Logging
Logs must not contain:
- raw credentials,
- copied source evidence bodies,
- or unnecessary personal data.

### Claude Code permission boundaries
The runtime `.claude/settings.json` is intended to keep:
- inputs read-only,
- outputs writable,
- logs writable,
- secrets unreadable,
- and dangerous shell/network commands disallowed by default.

---

## 12. OSS, licensing, and policy

This repository must be operated under a clear internal policy for:
- dependency allowlisting,
- license review,
- transitive dependency audit,
- SBOM generation,
- vulnerability triage,
- and release approval.

At the current scaffold stage, the repository should be treated as **policy-aware but not yet fully legally cleared for unrestricted external redistribution** until project-specific legal review is completed.

See `docs/oss-compliance-and-license-plan.md`.

---

## 13. Missing items before 100/100

The major missing items are:
- stronger connection adapters,
- true runtime config loading from YAML + environment,
- idempotent batch execution,
- full output persistence,
- review queue schema enforcement,
- API pagination and retry handling,
- dead-letter behavior for malformed records,
- richer exception taxonomy,
- stronger CI quality gates,
- and legal/license completion.

A categorized gap list is documented in `docs/production-readiness-gap.md`.

---

## 14. Recommended development direction

Recommended sequence:
1. finalize schemas and status taxonomy
2. unify runtime and source configuration handling
3. implement deterministic output writers
4. implement live API adapters with retry/backoff and mock-based tests
5. add fail-safe fallback from API/MCP to export mode
6. add CI gates and security checks
7. add observability, runbooks, and incident handling
8. complete OSS and licensing review

---

## 15. Minimal local development commands

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
pytest
bash scripts/check_all.sh
```

---

## 16. Final note

This repository is a **serious, governance-aware scaffold**.
It is already useful for:
- designing the system,
- aligning runtime behavior,
- and guiding future implementation.

However, it should not be presented as a finished production system yet.
The documentation in this repository is intended to make the path from **10/100** to **100/100** explicit, reviewable, and executable.
