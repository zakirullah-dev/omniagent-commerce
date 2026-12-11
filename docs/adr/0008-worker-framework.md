# ADR 0008: Background worker framework

Status: Accepted
Date: 2026-12-11

## Context
Workers run the outbox relay, sync, webhooks, ingestion, sweepers and reconciliation. The plan named arq or Dramatiq. arq's PyPI page now says it is in maintenance-only mode.

## Decision
- Use Dramatiq with the Redis broker for job delivery.
- Durable work lives in Postgres (outbox rows, ingestion jobs). A Redis message only says "go look"; if Redis loses it, a sweeper finds the row and re-queues it.
- Every job is idempotent, keyed by a deterministic UUIDv5.
- One queue per workload (outbox, sync, ingestion, sweepers) so each scales separately.
- Schedules run as Kubernetes CronJobs that enqueue jobs.

## Why
- Dramatiq is actively maintained, has retries, time limits and middleware built in.
- Keeps Redis disposable, as the stack rules require.

## Consequences
- Async code inside jobs needs Dramatiq's AsyncIO middleware; check it against the pinned version before use.
- If queue durability ever becomes critical, switch the broker to RabbitMQ with a new ADR.
