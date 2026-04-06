# Security Policy

## Supported use
This repository is intended for controlled engineering and runtime packaging of a three-way matching workflow.
It should not be used as-is for autonomous upstream mutation without additional approval and hardening.

## Reporting
If you identify a security issue, report it through the maintainers' chosen private channel rather than opening a public issue containing exploit details.

## Security priorities
Highest-priority risks include:
- secret exposure
- unintended upstream writes
- source evidence modification
- log leakage of sensitive data
- overly broad Claude Code permissions
- unsafe MCP server usage

## Immediate containment guidance
If you suspect:
- credentials leaked,
- an MCP server executed unintended write operations,
- or source evidence was altered,

stop using the affected runtime instance and rotate credentials as appropriate.
