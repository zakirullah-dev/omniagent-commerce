# ADR 0007: Vector index layout

Status: Accepted
Date: 2026-12-11

## Context
Qdrant can hold tenants in one shared collection (filtered by a tenant payload) or one collection per tenant. Our plan chooses the embedding model per tenant, and vectors from different models have different sizes. ADR 0002 already says each tenant has its own collections.

## Decision
- One Qdrant collection per tenant and purpose, named `<tenant_id>__<purpose>__v<n>` (for example `acme__catalog__v1`).
- Every point still carries `tenant_id` in its payload, and every query filters on it as a second guard.
- Code reaches Qdrant only through the retrieval interface in packages/retrieval, which picks the collection from the verified tenant.
- Re-embedding creates a new `v<n+1>` collection and switches an alias, so search never sees a half-built index.

## Why
- Different tenants can use different embedding models and vector sizes.
- Strong isolation and simple deletion: removing a tenant drops its collections.
- We expect tens of tenants, not thousands, so per-collection overhead is small.

## Consequences
- Each collection uses memory. Above roughly 100 tenants we revisit with Qdrant's shared collection plus `is_tenant` index or custom sharding.
- Collection creation is part of tenant onboarding.
