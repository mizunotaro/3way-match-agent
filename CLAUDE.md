# Development Instructions for Claude Code

This file applies to the **repository root**.

## Purpose
Develop and maintain a reusable template for operating a three-way matching workflow with Claude Code + Cowork.

## Do not assume
- this repository root is the live runtime folder
- organization-specific process names or company names
- production credentials are available in the repository

## Source of truth separation
- development assets: repository root
- runtime assets: `scaffolds/claude-runtime/`

## When making changes
1. update reusable code in `src/`
2. update tests in `tests/`
3. update the runtime template in `scaffolds/claude-runtime/` if behavior changes
4. update `docs/runtime-package-spec.md` when the runtime package shape changes

## Runtime template goals
- portable to another environment by folder copy
- explicit input/output/log paths
- safe default permissions
- generic wording
