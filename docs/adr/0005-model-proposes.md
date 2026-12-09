# ADR 0005: The model proposes; typed code decides

Status: Accepted
Date: 2026-12-09

## Context
Language models can be wrong or manipulated by the text they read (prompt injection). They must not control money, identity or data access.

## Decision
- The model may only propose an intent with typed arguments (Pydantic, strict). Typed services validate the proposal and decide.
- Identity, tenant, amounts, prices and permissions never come from model output. They come from the verified session, the database and the policy engine.
- Tools take no customer identifiers as arguments. The tool reads the customer from the request context.
- Any turn that has seen untrusted content (customer messages, emails, web pages) loses its write tools for that turn.
- Writes go through policy checks, approvals (ADR 0004) and the outbox (ADR 0003).
- The model gets typed error codes back, not stack traces or internal data.

## Consequences
- A fooled model can at worst propose something that code then rejects.
- Every action is testable without a model: tests can call the services directly.
- More code to write: schemas, validators and policy rules for every action.
- Some flexible requests need a human handoff instead of letting the model improvise.