# ADR 0001: Tech stack

Status: Accepted
Date: 2026-12-08

## Context
We need a multi-tenant, multi-agent retail platform that runs the same on a laptop and in the cloud.

## Decision
- Language: Python 3.12, managed with uv
- Web API: FastAPI
- Agents: LangGraph, with state saved in Postgres
- Tools for agents: FastMCP
- Data checks: Pydantic v2
- Main database: PostgreSQL 16, with row-level security per tenant
- Cache: Redis 7, for temporary data only
- Vector search: Qdrant
- Local running: Docker Compose on WSL2 Ubuntu
- Quality: pytest for tests, ruff for style, mypy for type checks

## Why
- Each tool is widely used in production and well documented.
- Postgres keeps business records and agent state in one reliable place.
- Docker makes the laptop setup match the server.

## Consequences
- Developers need WSL2 or Linux and Docker.
- Changing a tool later needs a new ADR.