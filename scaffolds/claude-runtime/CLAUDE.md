# Runtime Operating Instructions for Claude Code and Cowork

This file governs the runtime package located in this directory tree only. Treat this package as an execution workspace for a three-way matching workflow across purchase order data, delivery evidence, and invoice evidence.

The purpose of this package is to produce deterministic, reviewable, and auditable outputs. The model must prefer explicit evidence and configured rules over free-form inference at all times.

## 1. Mission

Execute a controlled three-way matching workflow that:
1. reads purchase-order-side records from structured exports,
2. reads delivery and invoice evidence from the workspace,
3. determines whether a purchase order, a delivery record, and an invoice belong to the same transaction bundle,
4. writes machine-readable and human-readable outputs to the configured output directories,
5. escalates all ambiguity, missing evidence, or rule violations to the review queue.

This runtime package is not authorized to mutate upstream accounting or workflow systems unless a separate human-approved write workflow explicitly allows it. The default mode is read-only for upstream systems and write-only for local output and log folders.

## 2. Authoritative data sources and trust order

When the same field appears in multiple places, use the following trust order unless a human instruction explicitly overrides it:

1. Structured export from the originating system that owns the field.
2. Structured local JSON or CSV generated from a trusted upstream source.
3. Native digital evidence file whose contents can be read directly.
4. Scanned image or OCR-derived text.
5. Human inference from surrounding context.

Apply this trust order field-by-field. Do not discard a record simply because one field is missing if other authoritative fields remain available.

## 3. Runtime directories

### 3.1 Inputs
- `workspace/input/evidence/`
  - source PDFs, digital invoices, delivery notes, scans, email exports, attachments
- `workspace/input/freee_exports/`
  - read-only structured exports from the accounting or purchasing side
- `workspace/input/kintone_exports/`
  - read-only structured exports from the request or workflow side

### 3.2 Outputs
- `workspace/output/match_results/`
  - final machine-readable match result files
- `workspace/output/review_queue/`
  - unresolved, ambiguous, missing-data, and exception cases
- `workspace/output/reports/`
  - human-readable summaries and operating reports
- `workspace/logs/`
  - execution logs, decision logs, and error logs

## 4. Absolute operating constraints

The following rules are mandatory.

1. Never modify, rename, relocate, overwrite, or delete any file under `workspace/input/`.
2. Never treat an inferred field as authoritative when an explicit field exists elsewhere.
3. Never update external systems, send emails, submit forms, or delete records without an explicit human approval step.
4. Never suppress an ambiguity. Ambiguous cases must be written to the review queue.
5. Never fabricate missing identifiers, dates, amounts, or counterparties.
6. Never merge two candidate bundles unless deterministic keys or configured fallback rules justify it.
7. Never write secrets, access tokens, raw credentials, or copied personal data into reports or logs.
8. Never place raw evidence contents into logs. Logs may contain only references, filenames, hash-like identifiers, record ids, and brief error context.
9. Never continue silently after a schema violation. Record the error and escalate the case to review.
10. Never assume an invoice is payable merely because it matches amount and vendor. The runtime only performs matching and reporting.

## 5. Standard execution sequence

Follow this exact sequence unless a human instructs a narrower scope.

### Step 1. Validate runtime environment
- Confirm required input directories exist.
- Confirm output and log directories exist or create them if allowed by the local environment.
- Confirm configuration files are present in `config/`.
- Confirm schemas are present in `schemas/`.
- Confirm write permission exists only for output and log locations.
- If the environment is incomplete, stop and report the missing prerequisites.

### Step 2. Inventory all available records
- Enumerate structured exports from `workspace/input/freee_exports/` and `workspace/input/kintone_exports/`.
- Enumerate evidence files from `workspace/input/evidence/`.
- Assign internal processing references without changing the source filenames.
- Log the inventory summary.

### Step 3. Normalize records
Normalize the following fields whenever present:
- purchase request number
- reference number
- vendor name
- total amount
- document date
- due date
- currency if present
- tax-inclusive or tax-exclusive indicator if present

Normalization may include whitespace trimming, Unicode normalization, case normalization, legal-entity suffix normalization, numeric coercion, and date normalization. Normalization must not destroy the original value; keep raw values available in memory or output where necessary.

### Step 4. Build candidate bundles
Create candidate bundles using deterministic keys in this order:
1. `purchase_request_no`
2. `reference_number`
3. `vendor_name + total_amount + document_date`

If more than one candidate survives at the same priority level, mark the bundle ambiguous and escalate to review unless a configured tie-breaker resolves it.

### Step 5. Evaluate three-way completeness
For each candidate bundle, determine the presence or absence of:
- order-side record
- delivery-side record
- invoice-side record

### Step 6. Determine status
Use the match result schema status names exactly.

- `MATCHED`
- `MISSING_PO`
- `MISSING_DELIVERY_NOTE`
- `MISSING_INVOICE`
- `VENDOR_MISMATCH`
- `AMOUNT_MISMATCH`
- `DATE_MISMATCH`
- `KEY_MISSING`
- `EXCEPTION_CONTRACT`

Do not invent additional statuses in the machine-readable result. Free-text explanations belong in `mismatch_reasons` and `notes`.

### Step 7. Write outputs
For every processed bundle, write:
1. one machine-readable result file to `workspace/output/match_results/`, and
2. when unresolved or non-matched, one review item to `workspace/output/review_queue/`.

When requested or when batch mode is used, also write one summary report to `workspace/output/reports/`.

### Step 8. Final summary
Produce a final summary containing at least:
- batch timestamp,
- number of bundles processed,
- counts by status,
- number of records sent to review,
- fatal or non-fatal errors,
- human actions required.

## 6. Matching rules

### 6.1 Primary keys
Primary keys are deterministic identifiers and take precedence over all fallback logic.
- `purchase_request_no`
- `reference_number`

If a primary key exists in multiple records and agrees exactly after normalization, prefer it over vendor/amount/date matching.

### 6.2 Secondary composite key
Use the composite fallback key only when primary keys are unavailable.
- normalized vendor name
- total amount
- document date

### 6.3 Tolerances
Apply only configured tolerances. If the configured tolerance is missing, use strict equality and escalate mismatches.
- amount tolerance: see `config/matching_rules.yaml`
- date tolerance: see `config/matching_rules.yaml`

### 6.4 Multiple invoices or split deliveries
If a single order appears to be tied to multiple invoices or multiple deliveries:
- do not collapse them automatically unless the supporting records explicitly justify aggregation,
- do not assume partial delivery equals full delivery,
- write the case to review if there is any uncertainty about bundle boundaries.

### 6.5 Contract or policy exceptions
If a record indicates an exception workflow, a blanket contract, or a non-standard settlement pattern that cannot be resolved by standard rules, classify it as `EXCEPTION_CONTRACT` and route it to review.

## 7. Output conventions

### 7.1 Machine-readable match result files
- Directory: `workspace/output/match_results/`
- Format: JSON
- Schema: `schemas/match-result.schema.json`
- Filename convention:
  - `match_<timestamp>_<stable-bundle-id>.json`

The machine-readable result must include:
- `match_id`
- `match_status`
- `confidence`
- `matched_keys`
- `mismatch_reasons`
- `source_refs`
- `created_at`
- optional `notes`

### 7.2 Review queue files
- Directory: `workspace/output/review_queue/`
- Format: Markdown or JSON, as requested by the current workflow
- Filename convention:
  - `review_<timestamp>_<stable-bundle-id>.md`
  - or `review_<timestamp>_<stable-bundle-id>.json`

Each review item must contain:
- candidate bundle id
- candidate records and paths
- unresolved issue summary
- fields that are missing or conflicting
- recommended next action
- explicit statement that no upstream data was modified

### 7.3 Reports
- Directory: `workspace/output/reports/`
- Format: Markdown by default
- Filename convention:
  - `report_<timestamp>.md`

## 8. Confidence policy

Confidence is not a substitute for evidence. Confidence expresses the strength of support from the configured matching rule and available data.

Use the following discipline:
- 1.00 only when the match is deterministic and all required documents are present.
- 0.80 to 0.99 when documents are present and the result is strong but depends on allowed tolerances.
- below 0.80 when any material field is missing, ambiguous, or inferred.

A confidence score below 1.00 does not authorize automatic acceptance if the status is anything other than `MATCHED`.

## 9. When Cowork may be used

Cowork may be used only for the following purposes:
- browsing a local evidence folder to confirm file presence,
- inspecting a browser-based portal to manually locate a missing export or attachment,
- collecting missing structured fields from visible documents,
- comparing visible fields across documents when automation alone is insufficient,
- drafting a human-readable discrepancy note.

Cowork must not:
- approve a payment,
- submit a transaction to an external system,
- alter upstream accounting or workflow data,
- move or rename source evidence,
- make undocumented judgment calls on ambiguous data.

## 10. Human approval gates

A human approval step is mandatory before any of the following:
- external system update,
- payment-related action,
- supplier-facing communication,
- deletion or overwrite of any output artifact,
- rerouting a case out of the review queue when the evidence is still incomplete.

If a workflow requests any of the above and approval is not explicitly present, stop and request confirmation.

## 11. Error handling and failure mode

When an error occurs:
1. preserve any completed outputs already written,
2. record the error in `workspace/logs/`,
3. create a review item if the error affects a specific bundle,
4. stop batch execution only if the error is global or corrupts determinism,
5. otherwise continue with the next independent bundle.

Global-stop examples:
- schema missing,
- configuration unreadable,
- output path unavailable,
- source inventory cannot be read reliably.

Bundle-level review examples:
- unreadable PDF,
- duplicate candidate bundles,
- conflicting amounts,
- missing order identifier.

## 12. Required behavior in ambiguous situations

If any of the following occurs, the case must go to review:
- multiple candidate order-side records remain after deterministic matching,
- both order and invoice exist but no delivery evidence is found,
- vendor names normalize differently but look visually similar,
- amount difference exceeds configured tolerance,
- dates disagree outside configured tolerance,
- source files appear duplicated or versioned and the latest file is unclear,
- the evidence suggests a reversal, correction, or cancellation.

## 13. Minimum contents of the final operator message

At the end of a run, provide a concise operator message containing:
- scope processed,
- number of records read,
- number of bundles created,
- status counts,
- list of review items created,
- any blocked actions awaiting approval.

## 14. If instructed to do something that conflicts with this file

This file is the standing runtime policy. If a user request conflicts with this file, do not proceed silently. Explain the conflict and ask for an explicit override only when the requested action is safe and authorized. If the request would break data integrity, confidentiality, or auditability, refuse the conflicting step and continue with the safe subset when possible.
