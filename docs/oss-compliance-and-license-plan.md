# OSS Compliance and License Plan

This repository must not be treated as fully cleared for unrestricted external redistribution until legal and policy review are completed.

## 1. Objective

The target state is a repository that can be:
- developed safely,
- released in a controlled manner,
- and operated without avoidable license or OSS policy surprises.

## 2. What “clearance” requires

A genuine clearance process requires all of the following:
- dependency inventory
- transitive dependency inventory
- license identification
- policy allow/deny decision
- vulnerability review
- attribution / notice determination
- distribution model decision
- record of legal or policy sign-off

## 3. Required artifacts

A mature repository should include or generate:
- SBOM
- dependency lockfiles
- third-party license summary
- notice file if required by chosen licenses
- release-time dependency audit report
- security exception register if any exception exists

## 4. Recommended policy questions

Before calling the repository “cleared,” answer:
1. Is the repository internal-only or externally distributed?
2. What outbound license will govern repository-owned code?
3. Which inbound licenses are allowed?
4. Are copyleft dependencies allowed? If yes, under what conditions?
5. How are transitive dependency changes reviewed?
6. Who signs off on a release?

## 5. Practical next steps

1. add dependency scanning to CI
2. generate SBOM at build time
3. create third-party dependency inventory
4. review licenses and classify by policy
5. finalize project distribution/license model
6. record sign-off in release governance

## 6. Important caution

Using third-party MCP servers or wrappers does not remove the need for compliance review.
The repository must account for:
- direct Python dependencies,
- Node/npm dependencies used by scripts or MCP servers,
- and packaged runtime tooling referenced in documentation or automation.
