# ADR 0002: Multi-tenancy with row-level security

Status: Accepted
Date: 2026-12-09

## Context
Many retail clients (tenants) share one platform. One tenant must never see another tenant's data, even if the application code has a bug.

## Decision
- One shared PostgreSQL database. Every tenant-owned table has a `tenant_id` column, and `tenant_id` is the first column of every index.
- Row-level security is enabled and forced on those tables. A policy shows only rows where `tenant_id` matches `app.tenant_id`, which is set with `SET LOCAL` at the start of every transaction.
- The application connects as a role that does not own the tables and cannot bypass RLS.
- The tenant comes from the verified identity, never from model output or request input.
- Thread IDs carry a tenant prefix. Each tenant also has its own keys, vector collections and quotas.

## Consequences
- Isolation is enforced by the database, not only by the code.
- One database is simple to run and to migrate.
- Every query needs the tenant set first. Tests must prove that a cross-tenant read returns nothing.
- A noisy tenant can affect the others. A large tenant can move to its own database later.