# ADR 0004: Approvals bound to a payload fingerprint

Status: Accepted
Date: 2026-12-09

## Context
Some actions (refunds over a limit, purchase orders) need human approval. An approval must never cover a different or changed action than the one the approver saw.

## Decision
- An approval stores a fingerprint: a hash of the exact action payload (type, target, amount in minor units, currency, tenant).
- The approval ID is deterministic (UUIDv5 from the tenant and the fingerprint).
- Approvals are single-use and expire (default 30 minutes; set per tenant).
- At commit, code recomputes the fingerprint, checks that it matches, is unused and has not expired, and checks the business rules again. Only then does it write the record and its outbox row.
- The approver's identity comes from the verified session, never from model output.

## Consequences
- A changed amount or target needs a new approval.
- Stale or replayed approvals are rejected.
- Approvers may sometimes need to approve again after a change or an expiry.
- Every approval and its use is written to the audit log.