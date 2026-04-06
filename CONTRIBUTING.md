# Contributing

## Scope
This repository is a governance-aware engineering scaffold. Changes must preserve:
- generic design,
- tenant neutrality,
- explicit security boundaries,
- runtime portability,
- and documentation consistency.

## Required for substantial changes
- update code and tests together
- update runtime template when runtime behavior changes
- update docs when architecture, operations, or policies change
- explain security impact for any change touching permissions, MCP, secrets, or write flows

## Pull request expectations
A substantial change should document:
- problem statement
- design approach
- affected files
- test evidence
- backward compatibility impact
- security considerations
- operational considerations

## Do not merge changes that
- embed secrets
- hardcode tenant identifiers
- silently widen permissions
- weaken read-only boundaries without explanation
- add write-capable upstream flows without explicit approval design
