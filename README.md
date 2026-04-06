# 3way-match-agent

`3way-match-agent` is a **generic engineering repository** for building and governing a controlled three-way match workflow across:
- purchase-order-side data,
- delivery evidence,
- invoice evidence,
- and the integration layers that connect those records to upstream systems such as **freee** and **kintone**.

This repository deliberately separates:
1. the **engineering workspace** used by humans and coding agents, and
2. the **portable runtime package** that can be copied into a separate execution environment for **Claude Code + Cowork**.

The project is intentionally generic. It does **not** embed tenant names, irreversible business actions, or secret material in version-controlled files.

---

## 1. Executive summary

### What this repository is
This repository is a **production-oriented scaffold and governance baseline** for a three-way matching system.
It provides:
- repository structure,
- runtime packaging,
- Claude Code / Cowork instructions,
- MCP definitions,
- adapter boundaries,
- matching logic scaffolding,
- tests,
- and operational documentation.

### What this repository is not
It is **not yet a fully production-ready implementation** of an autonomous three-way match service.
The current state should be treated as:
- a strong design baseline,
- a controlled PoC scaffold,
- and a governance-first runtime template.

A true “100/100” state requires additional work in:
- connection hardening,
- idempotent execution,
- retry and backoff,
- deterministic output persistence,
- full schema validation,
- security enforcement,
- CI/CD quality gates,
- SBOM / OSS compliance,
- operational runbooks,
- and incident-ready fail-safe handling.

See:
- `docs/production-readiness-gap.md`
- `docs/production-target-blueprint.md`
- `docs/api-mcp-integration-strategy.md`
- `docs/oss-compliance-and-license-plan.md`

---

## 2. Repository goals

The goals of this repository are:

1. **Stability**  
   Changes should be incremental, testable, and observable.

2. **Robustness**  
   Partial failures, malformed inputs, and external API issues must fail safely.

3. **Reproducibility**  
   The same inputs should produce the same outputs under the same rules.

4. **Extensibility**  
   Integrations, matching rules, document parsers, and output writers should be replaceable.

5. **Maintainability**  
   Humans, OpenCode, Claude Code, Codex, and other coding agents should all be able to work in the repository without hidden assumptions.

6. **Security**  
   Secrets, upstream mutation, evidence integrity, and permission boundaries must be explicit.

7. **Performance**  
   The design must scale from small PoC batches to larger controlled batch execution.

8. **Compliance and governance**  
   Licensing, dependency provenance, approval gates, and auditability must be documented and enforceable.

---

## 3. Repository layers

## 3.1 Development layer (repository root)
The repository root is the **engineering workspace**.
It is intended for:
- human contributors,
- OpenCode,
- Z.AI GLM,
- Claude Code,
- Codex,
- CI runners,
- and future automation tools.

Typical activities here:
- editing code,
- authoring prompts,
- maintaining schemas,
- adding tests,
- updating governance documents,
- and generating deployable runtime templates.

Key directories:
- `src/` — implementation scaffold
- `tests/` — automated tests and fixtures
- `docs/` — architecture, governance, runbooks, target-state design
- `scripts/` — helper scripts and wrappers
- `.claude/` — project-scoped Claude Code development settings
- `.mcp.json` — project-scoped MCP definitions for development
- `.github/workflows/` — CI templates and quality gates

## 3.2 Runtime layer (`scaffolds/claude-runtime/`)
This is the **portable runtime template**.
It is designed to be copied to a separate execution environment and then used by:
- Claude Code,
- Claude Cowork,
- or a human operator supervising those tools.

The runtime package includes:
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

The architectural principle is:
**business rules stay inside the repository; connectivity stays in adapters or MCP wrappers; no external system is treated as the matching engine.**

---

## 5. Design principles

## 5.1 Read first, write later
The default posture is:
- read from upstream,
- match locally,
- review locally,
- write upstream only through explicit human-approved steps.

## 5.2 Idempotency first
Any future batch runner must be designed so that:
- rerunning the same input batch does not corrupt outputs,
- duplicate upstream updates are prevented,
- and the same bundle id always maps to the same processing identity.

## 5.3 Evidence preservation
Inputs are immutable.
No process should:
- rename source evidence,
- edit source evidence,
- delete source evidence,
- or rewrite original exports.

## 5.4 Safe degradation
When upstream connections fail:
- prefer exports over live calls,
- prefer review queue over silent drops,
- and prefer local persistence over in-memory-only execution.

## 5.5 Generic repository, environment-specific runtime
The repository must remain generic.
Environment-specific information belongs in:
- `.env` (runtime-local),
- `.claude/settings.local.json`,
- user-level Claude Code settings,
- or managed enterprise settings.

---

## 6. Connection strategy: exports, APIs, and MCP

This project intentionally supports **three integration modes**.

## 6.1 File/export mode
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

This is the preferred mode for early hardening.

## 6.2 Direct API mode
Use when you need:
- deterministic service behavior,
- explicit retries,
- typed response parsing,
- pagination control,
- rate-limit handling,
- and controlled upstream mutation.

This is the preferred mode for:
- stable service implementations,
- schedulers,
- and batch processing.

## 6.3 MCP mode
Use when you need:
- interactive operator-assisted inspection,
- Claude Code or Cowork access to upstream tools,
- exploratory triage,
- or guided retrieval during review.

MCP is powerful, but it is not the safest default for autonomous write flows.
The repository therefore treats MCP as:
- a **tooling and retrieval layer**, not
- the **business-rule source of truth**.

For more detail, see `docs/api-mcp-integration-strategy.md`.

---

## 7. Why the runtime package exists

The runtime package exists because the files required to **execute** a three-way match workflow with Claude Code + Cowork are not identical to the files required to **develop** the repository.

The runtime package isolates:
- runtime instructions,
- runtime prompts,
- runtime permissions,
- runtime MCP definitions,
- runtime schemas,
- and runtime workspace directories.

That separation makes it possible to:
- copy the runtime package into a clean execution environment,
- avoid mixing source-code editing with business-operation execution,
- and keep the engineering repository generic and reusable.

---

## 8. Current maturity vs. target maturity

## 8.1 Current maturity
The current repository should be treated as approximately:
- **good scaffold quality**,
- **good documentation baseline**,
- **good runtime packaging baseline**,
- **partial test coverage**,
- **non-production integration hardening**.

It is **not yet** a 100/100 production implementation.

## 8.2 Target maturity (“100/100”)
A 100/100 state would include, at minimum:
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
- and incident-response-safe logging.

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

## 10. Key files and their roles

### Root-level governance and development files
- `README.md` — Japanese/English-oriented repository overview (this file is the primary reference in Japanese environment projects; `README_en.md` is the English companion)
- `README_en.md` — English version of the repository overview
- `AGENTS.md` — project-wide agent conventions for development tools
- `CLAUDE.md` — development-scoped Claude Code instructions
- `.claude/settings.json` — shared Claude Code development settings
- `.mcp.json` — shared MCP definitions for development
- `CONTRIBUTING.md` — contribution rules and review expectations
- `SECURITY.md` — vulnerability reporting and security expectations

### Runtime template files
- `scaffolds/claude-runtime/CLAUDE.md` — runtime instructions for Claude Code / Cowork
- `scaffolds/claude-runtime/.claude/settings.json` — runtime permissions
- `scaffolds/claude-runtime/.mcp.json` — runtime MCP config
- `scaffolds/claude-runtime/prompts/*.md` — reusable runtime prompts
- `scaffolds/claude-runtime/config/*.yaml` — runtime rules and path settings
- `scaffolds/claude-runtime/schemas/*.json` — runtime input/output schemas
- `scaffolds/claude-runtime/workspace/` — runtime input/output/log/state layout

---

## 11. Runtime workflow

## 11.1 Create a runtime instance
```bash
bash scripts/copy_runtime_scaffold.sh /path/to/runtime-instance
cd /path/to/runtime-instance
cp .env.example .env
```

## 11.2 Provide credentials and paths
Populate `.env` with environment-specific values only.
Do not commit it.

## 11.3 Place inputs
- evidence files → `workspace/input/evidence/`
- freee exports → `workspace/input/freee_exports/`
- kintone exports → `workspace/input/kintone_exports/`

## 11.4 Run in controlled mode
Open Claude Code or Cowork **inside the runtime instance**, not in the development repository root, when performing operational matching work.

## 11.5 Review outputs
- machine-readable results → `workspace/output/match_results/`
- unresolved cases → `workspace/output/review_queue/`
- reports → `workspace/output/reports/`
- logs → `workspace/logs/`

---

## 12. Quality strategy

The repository is moving toward a quality model with the following gates:
- formatting and linting,
- static typing,
- tests,
- configuration validation,
- dependency audit,
- security scan,
- and reproducible runtime packaging.

This repository includes starter files for:
- `pytest`
- `ruff`
- `mypy`
- `bandit`
- `pip-audit`
- `pre-commit`
- GitHub Actions CI

These are guardrails, not proof of full production readiness.

---

## 13. Testing strategy

Testing is expected at four levels:

1. **Unit tests**  
   Normalization, key construction, bundle evaluation, schema transformations.

2. **Fixture-based deterministic tests**  
   Given fixed JSON inputs, outputs should remain stable.

3. **Integration tests**  
   Adapter-level tests against mocked freee / kintone responses and controlled evidence files.

4. **Operational dry-run tests**  
   Runtime package copied to a clean directory, then executed in export mode.

Future work should add:
- golden-file tests,
- contract tests,
- performance tests,
- and chaos/failure-path tests.

---

## 14. Security model

### 14.1 Secrets
Secrets must never be committed.
Use:
- `.env` in runtime instances,
- user-level secret stores,
- or enterprise secret injection.

### 14.2 Evidence integrity
Source evidence is immutable.

### 14.3 Upstream mutation
No autonomous upstream mutation is allowed unless:
- the workflow explicitly allows it,
- the operator approves it,
- and the system can record what changed and why.

### 14.4 Logging
Logs must not contain:
- raw credentials,
- copied source evidence bodies,
- or unnecessary personal data.

### 14.5 Claude Code permission boundaries
The runtime `.claude/settings.json` is intended to keep:
- inputs read-only,
- outputs writable,
- logs writable,
- secrets unreadable,
- and dangerous shell/network commands disallowed by default.

---

## 15. Performance and scaling direction

A 100/100 implementation should evolve toward:
- batched export ingestion,
- pagination-safe API readers,
- bounded retries with backoff and jitter,
- structured concurrency limits,
- stable sorting and deterministic processing order,
- partial re-run capability,
- and incremental output writing.

Large-batch optimization should never bypass correctness or auditability.

---

## 16. OSS, licensing, and policy

This repository must be operated under a clear internal policy for:
- dependency allowlisting,
- license review,
- transitive dependency audit,
- SBOM generation,
- vulnerability triage,
- and release approval.

At the time of this scaffold, the repository should be treated as **policy-aware but not yet fully legally cleared for unrestricted external redistribution** until project-specific legal review is completed.

See `docs/oss-compliance-and-license-plan.md`.

---

## 17. What is still missing before “100/100”

The biggest missing items are:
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

A complete categorized gap list is in `docs/production-readiness-gap.md`.

---

## 18. Recommended development direction

Recommended order of work:

1. lock down schemas and status taxonomy
2. unify runtime and source configuration handling
3. implement deterministic output writers
4. implement live API adapters with retry/backoff and mock-based tests
5. add fail-safe fallback from API/MCP to export mode
6. add CI gates and security checks
7. add observability, runbooks, and incident handling
8. finalize OSS and licensing review

---

## 19. Minimal local development commands

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
pytest
bash scripts/check_all.sh
```

---

## 20. Final note

This repository is best understood as a **serious, governance-aware scaffold**.
It is already useful for:
- designing the system,
- aligning runtime behavior,
- and guiding future implementation.

But it should not be misrepresented as a finished production system.
The documentation in this repository is designed to make the path from **10/100** to **100/100** explicit, reviewable, and executable.
