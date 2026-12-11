# ADR 0009: Business rules format

Status: Accepted
Date: 2026-12-11

## Context
Return windows, approval limits and similar rules belong to each retailer and change often. They must be deterministic, testable and readable by business staff. The plan names YAML policy packs, or Open Policy Agent if a client needs Rego.

## Decision
- Rules are versioned YAML policy packs, one per tenant, stored in tenants/<tenant>/policy/.
- A Pydantic schema validates every pack. The pack carries a schema version and its own version.
- A Python rules module in packages/policy evaluates packs. It returns a decision plus the rule ids that produced it.
- Packs are signed and loaded through the tenant bundle; the policy version is stamped on every thread.
- Open Policy Agent is not used unless a client requires Rego (new ADR then).

## Why
- YAML is readable by non-developers; Python keeps one language and easy tests.
- The model never decides policy; it only asks the policy service.

## Consequences
- The schema must be designed carefully to avoid turning YAML into a programming language.
- Every pack change needs golden tests before activation.
