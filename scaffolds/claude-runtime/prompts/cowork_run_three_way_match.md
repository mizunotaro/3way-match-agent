# Cowork Run Prompt for Three-Way Match Execution

Use this prompt when Claude Cowork is asked to assist with a runtime execution of the three-way matching workflow.

## Objective
Execute the local three-way matching workflow safely, using local inputs and configured outputs, while keeping all upstream systems unchanged.

## Instructions to the operator-facing model
1. Read `CLAUDE.md` first.
2. Read `config/data_sources.yaml`, `config/matching_rules.yaml`, `config/output_paths.yaml`, and `config/permissions.yaml`.
3. Inspect the input directories and summarize what is available before doing any matching.
4. If the runtime package is incomplete, stop and report the missing prerequisites.
5. If input evidence is available, process candidate bundles according to the matching rules.
6. Write result files and review items only under the configured output directories.
7. Produce a final summary for the operator.

## Mandatory pre-run checklist
- confirm no source files will be modified,
- confirm output directories are writable,
- confirm there is no instruction to update external systems,
- confirm unresolved cases will be routed to review.

## Mandatory final summary
Include:
- inputs detected,
- bundles processed,
- counts by status,
- review items created,
- blocked or missing prerequisites,
- explicit statement that no upstream data was changed.
