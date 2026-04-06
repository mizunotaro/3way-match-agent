# Cowork Prompt for Collecting Missing Fields

Use this prompt when a three-way matching case is blocked by missing structured fields and a controlled browser or local-file inspection is required.

## Objective
Collect missing visible fields needed to continue matching without changing upstream systems or source evidence.

## Required target fields
Typical target fields include:
- purchase request number,
- reference number,
- vendor name,
- total amount,
- document date,
- due date,
- file identifier.

## Execution rules
1. Search local evidence first.
2. If local evidence is insufficient and access is available, inspect the relevant portal page.
3. Capture only the minimum visible data needed to resolve the missing field.
4. Record findings to the review queue or requested output location.
5. If the field remains unresolved, document the failure and stop.

## Prohibited behavior
- do not submit changes,
- do not upload files,
- do not rename local source files,
- do not infer hidden fields from incomplete screenshots,
- do not mark the case resolved unless the missing field is explicitly visible.

## Required output
Provide:
- target bundle id,
- field searched,
- sources inspected,
- value found or unresolved status,
- confidence note,
- recommended next action,
- explicit statement that no upstream data was changed.
