# migrations/

Alembic migrations: numbered scripts that create and change the Postgres tables, one step at a time, so every environment (local, staging, production) has the same schema.

Why here: the database schema is never changed by hand. Every table carries `tenant_id` and row-level security, and a migration is how those rules get applied and reviewed (plan sec. 5 and 6, ADR 0002).

Filled in: Phase 1.1 (core schema and row-level security), then every phase that adds tables (outbox, holds and approvals in Phase 2).
