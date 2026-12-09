# ADR 0003: Transactional outbox for writes to client systems

Status: Accepted
Date: 2026-12-09

## Context
Approved actions (returns, refunds, purchase orders) must reach the client's ERP or storefront exactly as recorded. A crash between our database write and the external call would lose a message or create a ghost record.

## Decision
- The domain record and its outbox row are written in one Postgres transaction in the platform database.
- A relay worker reads pending outbox rows and delivers them to the client system, with retries and backoff.
- Delivery is at-least-once. Every message carries a deterministic idempotency key (UUIDv5), so a repeated delivery has no extra effect.
- Messages for the same aggregate (for example one order) are delivered in order.
- A nightly reconciliation compares our records with the client system and flags any differences.

## Consequences
- No lost or ghost writes, even after a crash.
- External updates are eventually consistent: delivery can lag by seconds.
- Adapters must honour idempotency keys, or must check for an existing record before they create one.
- Failed messages need monitoring and a dead-letter view in the console.