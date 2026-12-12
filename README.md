# OmniAgent-Commerce

A multi-tenant, multi-agent platform for omnichannel retail: shopper chat, returns and exchanges, store assist, and purchase-order drafting. It connects to each client's existing ERP, POS and storefront.

Status: Phase 0 (setup and decisions).

## Principles
- The model proposes; typed code decides ([ADR 0005](docs/adr/0005-model-proposes.md)).
- Tenant isolation with Postgres row-level security ([ADR 0002](docs/adr/0002-tenancy-rls.md)).
- Writes to client systems go through a transactional outbox ([ADR 0003](docs/adr/0003-outbox.md)).
- Approvals are bound to the exact action, single-use and expiring ([ADR 0004](docs/adr/0004-approvals.md)).

## Stack
Python 3.12, uv, FastAPI, LangGraph, PostgreSQL 16, Redis 7, Qdrant. See [ADR 0001](docs/adr/).

## Run locally
Requirements: WSL2 Ubuntu (or Linux/macOS), Docker, uv.

```bash
cp .env.example .env      # then fill in the values
docker compose up -d      # start Postgres, Redis and Qdrant
docker compose ps         # all three should be "healthy"
uv sync                   # install Python dependencies
```

## Checks
```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy tests
uv run pytest
```

Pre-commit runs ruff and mypy through uv, the same as CI. Set it up once:
```bash
uv run pre-commit install
uv run pre-commit run --all-files   # check the whole repo
```

## Layout
- `services/`: deployable services (gateway, orchestrator, MCP servers, workers)
- `packages/`: shared libraries (contracts, adapters, retrieval, security)
- `tenants/`: per-tenant config bundles, policy packs and prompt packs
- `prompts/`: base prompt packs with versions
- `migrations/`: Alembic migrations
- `evals/`: evaluation suites (golden, injection, concurrency, isolation)
- `chaos/`: load scripts, model stub and fault scenarios
- `infra/`: Terraform, Helm charts and environment values
- `docs/adr/`: architecture decision records
- `tests/`: tests